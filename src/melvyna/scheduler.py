import asyncio
import math
import time
from email.utils import parsedate_to_datetime

from .collaboration import MEMORY, SOL_BRIEF
from .context import pack_paid, paid_limit, request_bytes, worker_limit, worker_output
from .credentials import ProblemError
from .providers import (
    COUNCIL,
    MAX_OUTPUT,
    PROFESSOR,
    PROFESSOR_MAX,
    REFEREE,
    ROSTER,
    SOL,
    SOL_OUTPUT,
    Model,
    Receipt,
    interrupted,
    visible_stream,
)
from .roles import POLICY, PROFESSOR_BRIEF, PROFESSOR_MODE
from .storage import Journal, digest, encode, safe_input


def worker_messages(system, packet):
    messages = [{"role": "system", "content": system}] if system else []
    messages.append(
        {"role": "user", "content": packet if isinstance(packet, str) else encode(packet)}
    )
    return messages


def worker_request(s, model, system, packet, *, output=None, effort=None):
    return {
        "model": model,
        "messages": worker_messages(system, packet),
        "stream": False,
        "max_tokens": worker_output(s, model, output),
        **s.models[model].options(s.manifest.get("effort") if effort is None else effort),
    }


def snapshot(models):
    return {k: v.model_dump() for k, v in models.items()}


def limits(calls, seconds=5400, output=MAX_OUTPUT, reserve=900):
    return {
        "calls": calls,
        "seconds": seconds,
        "parallel": 2,
        "input": 32000,
        "output": output,
        "review_seconds": reserve,
        "usd": 0,
    }


def retry_delay(receipt, *, default=60, now=None):
    value = receipt.get("retry_after", "").strip()
    if value:
        try:
            seconds = float(value)
        except ValueError:
            try:
                seconds = parsedate_to_datetime(value).timestamp() - (
                    time.time() if now is None else now
                )
            except (TypeError, ValueError, OverflowError, OSError):
                return default
        if math.isfinite(seconds) and seconds >= 0:
            return max(1, math.ceil(seconds))
    return default


def outage(receipt):
    return receipt["error"] != "quota" and (
        receipt.get("http_status") in (502, 503, 504, 524)
        or receipt["error"]
        in (
            "rate_limit",
            "http_502",
            "http_503",
            "http_504",
            "service_busy",
            "transport",
            "timeout",
        )
        or receipt["error"].startswith("unavailable_")
    )


class Scheduler:
    def __init__(self, journal, client):
        self.log = journal
        self.client = client
        self.manifest = journal.manifest
        self.cap = journal.limits
        self.models = {k: Model.model_validate(v) for k, v in self.manifest["catalog"].items()}
        self.sem = asyncio.Semaphore(self.cap["parallel"])
        self.lanes = {
            mid: asyncio.Semaphore(
                1 if mid == ROSTER[REFEREE] else self.manifest.get("model_parallel", {}).get(mid, 2)
            )
            for mid in self.models
        }
        if plan := self.manifest.get("swarm"):
            from .swarm import Window

            for mid in self.manifest["pool"][:2]:
                self.lanes[mid] = Window(
                    self.manifest["model_parallel"][mid], plan["provider_windows"].get(mid, {})
                )
        self.retry_budget = self.cap.get("http_retry_budget", 0)
        self.retry_used = sum("/http-retry-" in row["slot"] for row in journal.rows())
        self.retry_lock = asyncio.Lock()
        self.halt = None
        self.failures = dict.fromkeys(self.models, 0)
        self.retry_at = dict.fromkeys(self.models, 0.0)
        self.rate_limited = set()
        for mid, health in self.manifest.get("swarm", {}).get("provider_windows", {}).items():
            if mid in self.models:
                self.retry_at[mid] = health.get("retry_at", 0)
                self.failures[mid] = health.get("failures", 0)
                if health.get("rate_limited"):
                    self.rate_limited.add(mid)
        self.probes = {mid: asyncio.Lock() for mid in self.models}
        for row in sorted(journal.rows(), key=lambda r: r["finished"] or 0):
            if row["receipt"] and row["role"] not in ("professor", "sol", "opening", "astra"):
                value = journal.get(row["receipt"])
                self.observe(row["model"], value, row["finished"])
                lane = self.lanes.get(row["model"])
                if hasattr(lane, "record"):
                    lane.record(row["finished"] - row["started"], row["status"], outage(value))

    def observe(self, model, receipt, finished):
        self.rate_limited.discard(model)
        if receipt["error"] == "rate_limit":
            self.rate_limited.add(model)
        if outage(receipt):
            self.failures[model] += 1
            if (
                self.failures[model] >= 2
                or receipt.get("retry_after")
                or receipt["error"] in ("rate_limit", "unavailable_upstream")
            ):
                cooldown = self.manifest.get("cooldown", 60)
                delay = retry_delay(receipt, default=cooldown, now=finished)
                self.retry_at[model] = max(self.retry_at[model], finished + delay)
        else:
            self.failures[model] = 0
            if self.retry_at[model] <= finished:
                self.retry_at[model] = 0
        if receipt["error"] in (
            "quota",
            "credential",
            "configuration",
            "authentication",
            "permission",
            "bad_request",
        ):
            self.halt = receipt["error"]

    async def ask(self, slot, role, model, system, packet, *, effort=None):
        entry = self.models.get(model)
        if not entry or model != entry.id or model not in ROSTER.values():
            raise ProblemError("Unbound worker")
        if model == ROSTER[REFEREE] and role not in ("referee_a", "referee_b"):
            raise ProblemError("Independent referee is reserved for blind review")
        if role in ("professor", "sol", "opening"):
            raise ProblemError("Use the qualified consultation gate")
        if (model == ROSTER["kimi"] or role == "postdoc") and not (
            role == "postdoc"
            and model == ROSTER["kimi"] == self.manifest.get("postdoc")
            and (
                self.manifest["kind"] == COUNCIL
                or (
                    self.manifest["kind"] == "pilot"
                    and self.manifest.get("suite") == "firstproof-workshop"
                    and self.manifest.get("version") in (7, 8)
                    and slot in {j["id"] + "/postdoc" for j in self.manifest["jobs"]}
                )
                or (
                    self.manifest["kind"] == "research"
                    and (self.manifest.get("blocker") or self.manifest.get("opening_protocol"))
                    and not self.manifest.get("quick")
                )
            )
        ):
            raise ProblemError("Kimi is reserved for hard mathematical obstructions")
        frozen_effort = self.manifest.get("effort")
        if role == "postdoc":
            frozen_effort = self.manifest.get("postdoc_effort", frozen_effort)
        if frozen_effort is not None:
            if effort is not None and effort != frozen_effort:
                raise ProblemError("Cannot change frozen effort")
            effort = frozen_effort
        output = self.cap["output"]
        if role in ("author", "referee_a", "referee_b"):
            output = self.cap.get("draft_review_output", output)
        if (
            self.manifest.get("math_protocol") == 2
            and self.manifest.get("joint_research")
            and role in ("author", "repair", "strategy", "postdoc")
            and isinstance(packet, dict)
            and packet.get("team_tests" if role != "postdoc" else "attempts")
        ):
            from .packets import fit_notes

            def fits(trial):
                request = worker_request(self, model, system, trial, output=output, effort=effort)
                return request_bytes(request) <= worker_limit(self, model, output)

            packet = fit_notes(
                self.log, slot, packet, "attempts" if role == "postdoc" else "notes", fits
            )
        req = worker_request(self, model, system, packet, output=output, effort=effort)
        if (
            self.manifest.get("evidence_protocol") == 1
            and isinstance(packet, dict)
            and packet.get("research_memory")
            and request_bytes(req) > worker_limit(self, model, output)
        ):
            from .frontier import pack_memory

            def build(memory):
                return worker_request(
                    self,
                    model,
                    system,
                    {**packet, "research_memory": memory},
                    output=output,
                    effort=effort,
                )

            try:
                req = build(
                    pack_memory(
                        packet["research_memory"],
                        lambda memory: (
                            request_bytes(build(memory)) <= worker_limit(self, model, output)
                        ),
                        evidence={k: v for k, v in packet.items() if k != "research_memory"},
                    )
                )
            except ProblemError as exc:
                self.log.checkpoint("handoff_error/" + slot, {"error": str(exc)})
        if (
            self.manifest["kind"] == COUNCIL
            and role != "postdoc"
            and model not in self.manifest["pool"]
        ):
            raise ProblemError("Excluded worker")

        if slot == "research/postdoc" and "continue_diagnosis" in self.manifest:
            prior = Journal(self.manifest["continue_diagnosis"], self.log.path.parents[1])
            try:
                prior.verify()
                row = prior.call(slot)
                expected = {
                    k: v
                    for k, v in self.manifest.items()
                    if k not in ("continue_diagnosis", "feedback_comparison")
                }
                if not (
                    prior.manifest == expected
                    and expected.get("professor_mode") == "feedback"
                    and (prior.result("result/research") or {}).get("interruption")
                    == "A consultation is already reserved for this problem"
                    and not prior.call("consult")
                    and row
                    and row["status"] == "ok"
                    and row["role"] == "postdoc"
                    and prior.get(row["request"]) == req
                ):
                    raise ProblemError("Expected an identical interrupted diagnosis")
                receipt = Receipt.model_validate(prior.get(row["receipt"]))
                if receipt.actual != ROSTER["kimi"]:
                    raise ProblemError("Unverified postdoc")
                self.log.checkpoint(
                    "reused-diagnosis", {"run": prior.id, "receipt": row["receipt"]}
                )
                return receipt
            finally:
                prior.close()
        if self.manifest.get("adaptive_context"):
            if not self.preflight(slot, req, worker_limit(self, model, output)):
                return Receipt(status="failed", error="context_overflow")
        elif request_bytes(req["messages"]) + 128 > worker_limit(self, model, output):
            raise ProblemError("Input exceeds conservative byte bound")
        receipt = await self._worker(slot, role, req)
        return await self._retry_http(slot, role, req, receipt)

    def preflight(self, slot, req, ceiling):
        size = request_bytes(req)
        if self.manifest.get("expert_protocol") and req["model"] in (SOL, PROFESSOR):
            from .context import restore_input

            sectioned = "\n" in req["input"]
            value = restore_input(req["input"])
            packet = value.get("prior_waves", value)
            memory = packet.get("research_memory", {})
            record = {
                "sectioned": sectioned,
                "payload_sha256": digest(value),
                "omitted": memory.get("omitted_background_sha256", {}),
                "findings": {k: digest(v) for k, v in packet.get("findings", {}).items()},
            }
            if size > ceiling:
                # Preserve every byte for decomposition. This is never a dispatch intent.
                record["undelivered"] = self.log.put(value)
            self.log.checkpoint("packing/" + slot, record)
        if self.manifest.get("adaptive_context"):
            self.log.checkpoint(
                "context/" + slot,
                {
                    "model": req["model"],
                    "request_bytes": size,
                    "limit_bytes": ceiling,
                    "output_reserved": req.get("max_tokens", req.get("max_output_tokens")),
                    "fits": size <= ceiling,
                },
            )
        return size <= ceiling

    def _stop(self, role):
        review = role in ("referee_a", "referee_b", "checker", "calibration", "baseline")
        stop = self.log.deadline - self.cap.get("export_seconds", 0)
        if review:
            return stop
        stop -= self.cap["review_seconds"]
        if role != "author" and not (role == "repair" and self.manifest.get("solution")):
            stop -= self.cap.get("author_seconds", 0)
            if role not in ("postdoc", "independent_check", "postdoc_builder", "postdoc_tester"):
                stop -= self.cap.get("integration_seconds", 0)
        return stop

    async def wait_for_specialists(self, panel, wave, model):
        """Give a cooling author one chance to recover before skipping an entire panel."""
        limit = self.manifest.get("specialist_wait_seconds", 0)
        wake = self.retry_at[model]
        now = time.time()
        if self.halt or not 0 < wake - now <= limit or wake >= self._stop("author"):
            return
        key = "cooldown/" + panel
        saved = self.log.result(key) or self.log.checkpoint(
            key, {"model": model, "wave": wave, "until": wake}
        )
        if saved["wave"] == wave and wake <= saved["until"]:
            # No dispatch permits held. The ordinary probe lock admits a single fresh call.
            await asyncio.sleep(wake - now)

    async def _worker(self, slot, role, req, earliest=0):
        mid = req["model"]
        async with self.lanes[mid]:
            return await self._admit(slot, role, req, earliest)

    async def _admit(self, slot, role, req, earliest):
        mid = req["model"]
        # Recheck health after queuing. A preceding dispatch may have opened the circuit.
        if not earliest:
            async with self.sem:
                if not self.retry_at[mid] or self.log.call(slot):
                    return await self._dispatch(slot, role, req)
        # Never hold a global dispatch permit during backoff.
        async with self.probes[mid]:
            while True:
                now = time.time()
                wake = max(earliest, self.retry_at[mid])
                if wake > now:
                    if (
                        (
                            self.manifest["kind"] == COUNCIL
                            and (mid not in self.rate_limited or wake - now > 60)
                        )
                        or wake - now > 300
                        or wake >= self._stop(role)
                        or self.halt
                    ):
                        return Receipt(status="failed", error="paused")
                    await asyncio.sleep(wake - now)
                async with self.sem:
                    if self.retry_at[mid] <= wake:
                        return await self._dispatch(slot, role, req)

    async def _retry_http(self, slot, role, req, receipt):
        index = 1
        previous = slot
        while receipt.http_status in (502, 503, 504) and receipt.error != "quota":
            retry_slot = f"{slot}/http-retry-{index}"
            if self.log.call(retry_slot):
                receipt = await self._worker(retry_slot, role, req)
            else:
                finished = self.log.call(previous)["finished"]
                delay = retry_delay(
                    receipt.model_dump(), default=min(300, 60 * 2 ** (index - 1)), now=finished
                )
                earliest = finished + delay
                async with self.retry_lock:
                    if (
                        self.retry_used >= self.retry_budget
                        or self.log.remaining() < 1
                        or self.halt
                        or earliest >= self._stop(role)
                        or earliest - time.time() > 300
                    ):
                        break
                    self.retry_used += 1
                attempt = await self._worker(retry_slot, role, req, earliest)
                if attempt.error == "paused":
                    self.retry_used -= 1
                    break
                receipt = attempt
            previous = retry_slot
            index += 1
        return receipt

    async def _dispatch(self, slot, role, req, cost=0):
        safe_input(req)
        if role == "astra" and self.manifest["kind"] != "erdos-five":
            raise ProblemError("Astra lane requires the dedicated five-question campaign")
        if self.manifest.get("opening_protocol"):
            key = slot.removeprefix("research/sol/")
            task = self.manifest["tasks"].get(key)
            system = req["instructions"] if "instructions" in req else req["messages"][0]["content"]
            if not task or task["model"] != req["model"] or task["sha256"] != digest(system):
                raise ProblemError("Provider request differs from frozen assignment")
        stop = self._stop(role)
        existing = self.log.call(slot)
        if not existing:
            if self.halt:
                raise ProblemError("Provider paused: " + self.halt)
            if time.time() >= stop:
                raise ProblemError("Time reserve reached")
            if role == "repair" and self.log.remaining() < 3:
                raise ProblemError("Insufficient room for two fresh reviews")
        saved = self.log.reserve(slot, role, req, cost)
        if saved:
            return Receipt.model_validate(saved)
        capture = {}
        token = visible_stream.set(capture)
        try:
            duration = stop - time.time()
            if self.manifest.get("opening_protocol"):
                if role == "opening" and self.manifest.get("opening_seconds") is None:
                    duration = None
                else:
                    bound = (
                        self.manifest["opening_seconds"]
                        if role == "opening"
                        else self.manifest["request_seconds"]
                    )
                    duration = min(duration, bound)
            if role not in ("professor", "sol", "opening", "astra") and not self.manifest.get(
                "opening_protocol"
            ):
                duration = min(
                    self.cap.get("postdoc_seconds", 600) if role == "postdoc" else 600, duration
                )
            if self.log.unbounded_time:
                duration = self.cap.get("until_stopped_request_seconds")
            # Admission still checks the campaign and stage reserves above.
            if getattr(self.client, "wait_for_completion", False):
                duration = None
            async with asyncio.timeout(duration):
                if role == "sol":
                    receipt = await self.client.generate(req, sol=True)
                elif role == "postdoc":
                    receipt = await self.client.generate(req, postdoc=True)
                else:
                    receipt = await self.client.generate(
                        req, professor=role in ("professor", "opening", "astra")
                    )
        except TimeoutError:
            receipt = interrupted(capture, "local_deadline" if time.time() >= stop else "timeout")
        except asyncio.CancelledError:
            self.log.finish(slot, interrupted(capture, "interrupted_stream").model_dump())
            raise
        except ProblemError:
            receipt = Receipt(status="failed", error="configuration")
        finally:
            visible_stream.reset(token)
        value = self.log.finish(slot, receipt.model_dump())
        if role not in ("professor", "sol", "opening", "astra"):
            self.observe(req["model"], value, time.time())
            lane = self.lanes[req["model"]]
            if hasattr(lane, "record"):
                row = self.log.call(slot)
                lane.record(
                    row["finished"] - row["started"], row["status"], outage(value), row["finished"]
                )
        return Receipt.model_validate(value)

    def sol_request(self, packet):
        req = {
            "model": SOL,
            "reasoning": {"effort": "xhigh"},
            "store": False,
            "stream": True,
            "max_output_tokens": SOL_OUTPUT,
            "instructions": f"{POLICY}\n{SOL_BRIEF}\n{MEMORY}",
            "input": encode(packet),
        }
        if self.manifest.get("expert_protocol"):
            return pack_paid(req, paid_limit(self, SOL, SOL_OUTPUT))
        return req

    def approved_blocker(self):
        if self.manifest.get("opening_protocol"):
            return self.log.result("qualified/blocker")
        return self.manifest.get("blocker")

    async def opening(self):
        from .campaign import OPENING_COST, opening_request

        m = self.manifest
        if not (
            m.get("opening_protocol") == 1
            and m["mode"] == "live"
            and m.get("allow_openai")
            and m["kind"] == "research"
        ):
            raise ProblemError("Opening outside authorized campaign")
        req = opening_request(m["jobs"][0]["problem"], m.get("opening_research"))
        if digest(req) != m["opening_digest"] or not self.preflight(
            "opening", req, min(32000, paid_limit(self, PROFESSOR, MAX_OUTPUT))
        ):
            raise ProblemError("Opening differs from frozen plan")
        async with self.sem:
            return await self._dispatch("opening", "opening", req, OPENING_COST)

    async def sol(self, phase, packet):
        m = self.manifest
        plan = m.get("sol") or {}
        allowed = {"develop", "strengthen"} | {
            f"wave-{i}" for i in range(1, m.get("professor_waves", 0) + 1)
        }
        if not (
            m["kind"] == "research"
            and m["mode"] == "live"
            and m.get("allow_openai")
            and plan.get("model") == SOL
            and plan.get("effort") == "xhigh"
            and phase in allowed
            and self.approved_blocker()
            and packet.get("obstruction") == self.approved_blocker()
            and packet.get("original") == m["jobs"][0]["problem"]
            and (self.log.result("diagnosis") or {}).get("confirmed")
            and (
                (m.get("expert_protocol") != 2 and not m.get("direct_blocker"))
                or (
                    phase == "wave-1"
                    and plan.get("after_consultation")
                    and self.log.result("consultation/wave-1/tasks")
                    and (self.log.call("consult") or {}).get("status") == "ok"
                )
            )
        ):
            raise ProblemError("Unapproved Sol exchange")
        rate_in, rate_out = plan["rates"]
        cost = (self.cap["input"] * rate_in + SOL_OUTPUT * rate_out) / 1_000_000
        req = self.sol_request(packet)
        if not 0 < cost == plan["reserve"] or not self.preflight(
            "research/sol/" + phase, req, paid_limit(self, SOL, SOL_OUTPUT)
        ):
            raise ProblemError("Sol exchange exceeds frozen limits")
        async with self.sem:
            return await self._dispatch("research/sol/" + phase, "sol", req, cost)

    def professor_request(self, blocker, output_cap, prior):
        value = {"blocker": blocker.model_dump()}
        if prior:
            value["prior_waves"] = prior
        mode = self.manifest.get("professor_mode", "research")
        brief = PROFESSOR_BRIEF
        if self.manifest.get("direct_blocker"):
            brief = brief.replace("1 to 4 assignments", "exactly 1 assignment").replace(
                "under\n12000 UTF-8 bytes total", "with the full mathematical derivation"
            )
            brief += (
                "\nSpend your effort on proving or refuting the one stated implication. "
                "Keep the same question if unresolved. Use retained for the full argument. "
                "Assign a single decisive check on that argument, with proof and counterexample tests."
            )
        elif self.manifest.get("adaptive_context") and mode == "research":
            brief = brief.replace("under\n12000 UTF-8 bytes total", "with a complete derivation")
            brief += (
                "\nPut common definitions and exact hypotheses first in retained. Then use "
                "2 to 4 self-contained sections starting on separate lines LEMMA <id>: "
                "with ASCII IDs. Restate each needed premise, identify dependencies, give "
                "the complete proof, and assign each section a test. Aim under 40000 UTF-8 "
                "bytes total. Do not abbreviate an essential derivation to meet this target."
            )
        if self.manifest.get("evidence_protocol") == 1 and mode == "research":
            brief += (
                "\nEach task must also give parent_gap (exact missing step), implication "
                "(what success would establish), necessity (necessary, sufficient or equivalent) "
                "and distinct_from (why existing tasks cannot answer it). Reuse stable IDs."
            )
            if self.manifest.get("math_protocol") == 2:
                brief = brief.replace("1 to 4 assignments", "exactly 1 assignment")
                brief += (
                    "\nKeep a single priority. First try to prove or refute it yourself. "
                    "Give the two teams complementary tests of that same implication. "
                    "Reuse the existing ID for an unchanged question. Do not split off routine checks."
                )
                if self.manifest.get("closure_first"):
                    brief += (
                        "\nUse exactly one lowercase word for necessity: necessary, sufficient "
                        "or equivalent, relative to parent_gap. Put qualifications in implication."
                    )
        req = {
            "model": PROFESSOR,
            "reasoning": {"effort": "max"},
            "store": False,
            "stream": True,
            "max_output_tokens": output_cap,
            "instructions": brief + "\n" + PROFESSOR_MODE[mode],
            "input": encode(value),
        }
        if self.manifest.get("expert_protocol"):
            return pack_paid(req, paid_limit(self, PROFESSOR, output_cap))
        return req

    async def consult(self, blocker, *, wave=1, output_cap=None, prior=None):
        from .domain import qualify

        if self.approved_blocker() != blocker.model_dump():
            raise ProblemError("Blocker differs from the approved packet")
        mode = self.manifest.get("professor_mode", "research")
        if mode not in PROFESSOR_MODE or (mode == "feedback" and wave != 1):
            raise ProblemError("Unapproved Professor mode or wave")
        if self.manifest.get("expert_protocol") == 2 or self.manifest.get("direct_blocker"):
            from .expert import gate_receipt

            gate_receipt(self.log, prior)
            finding = self.log.result("diagnosis")
        else:
            finding = (
                self.log.result("diagnosis/sol" if self.manifest.get("sol") else "diagnosis") or {}
            )
        for i in range(1, wave):
            integration = self.log.result(f"integration/{i}") or {}
            if (
                not integration.get("advance")
                or not prior
                or prior != self.log.result(f"briefing/{wave}")
            ):
                raise ProblemError("Professor feedback or recovery has not been integrated")
            finding = self.log.result(f"diagnosis/wave-{i}") or {}
        if (
            finding.get("postdoc") != ROSTER["kimi"]
            or finding.get("confirmed") is not True
            or finding.get("packet") != digest(blocker.model_dump())
        ):
            raise ProblemError("The current research routes have no confirmed obstruction")
        if not 1 <= wave <= self.manifest.get("professor_waves", 1):
            raise ProblemError("Professor wave is outside the approved sequence")
        base_cap = self.cap.get("professor_output", self.cap["output"])
        expected_cap = min(PROFESSOR_MAX, base_cap * (2 ** (wave - 1)))
        output_cap = expected_cap if output_cap is None else output_cap
        if output_cap != expected_cap:
            raise ProblemError("Professor wave output ceiling changed")
        slot = "consult" if wave == 1 else f"consult/wave-{wave}"
        # A replay may read its own receipt after the budget or deadline has elapsed.
        existing = self.log.call(slot)
        cost = (
            0
            if existing
            else qualify(
                blocker,
                self.manifest,
                self.log.remaining(),
                self.log.deadline - time.time(),
                professor_output=output_cap,
            )
        )
        req = self.professor_request(blocker, output_cap, prior)
        if not self.preflight(slot, req, paid_limit(self, PROFESSOR, output_cap)):
            raise ProblemError("Blocker too large")
        async with self.sem:
            return await self._dispatch(slot, "professor", req, cost)
