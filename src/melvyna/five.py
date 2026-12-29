"""One parent, one non-renewing budget, no automatic retries."""

import asyncio
import json
import signal
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

from . import five_protocol as protocol
from .council import ERDOS_200
from .credentials import ProblemError
from .five_protocol import BUDGET, IDS, SOL_HOLD, cost
from .planning import file_text
from .providers import PROFESSOR, PROFESSOR_MAX, SOL, Client
from .report import export, progress
from .scheduler import Scheduler, limits
from .storage import HOME, Journal, digest, safe_input, save

KIND = "erdos-five"
MODELS = [PROFESSOR, SOL]


def inputs(home):
    missing = [p + ".md" for p in IDS if not (home / "blind" / (p + ".md")).is_file()]
    if missing:
        raise ProblemError("Missing private questions in .melvyn/blind: " + ", ".join(missing))
    originals = {p: file_text(home / "blind" / (p + ".md")) for p in IDS}
    if any(not text.strip() for text in originals.values()) or len(set(originals.values())) != 5:
        raise ProblemError("Expected five different nonempty questions in .melvyn/blind")
    baseline = file_text(Path("docs/erdos-200-five-review.md"))
    return originals, baseline


def manifest(originals, baseline, windows):
    cap = limits(48, output=PROFESSOR_MAX, reserve=0)
    cap.update(parallel=5, usd=BUDGET / 1_000_000, unbounded_time=True, input=protocol.INPUT[SOL])
    return safe_input(
        {
            "kind": KIND,
            "version": 2,
            "mode": "live",
            "allow_openai": True,
            "catalog": {},
            "paid_windows": windows,
            "limits": cap,
            "protocol": protocol.policy(),
            "originals": originals,
            "baseline": baseline,
            "jobs": [{"id": "root", "problem": ERDOS_200}],
        }
    )


def preview(originals, windows):
    batch = protocol.wave(originals, BUDGET, windows)
    if not batch:
        raise ProblemError("Cannot fund the first five questions and synthesis")
    held = sum(cost(req, windows, planning=True) for req in batch.values())
    print("Erdos 200 | USD 200 total, non-renewing | text | no retries")
    print("5 blind gpt-6.3-astra max -> gpt-6.2-sol xhigh -> five updated questions")
    print("Low progress -> Astra max web search and steering -> Sol xhigh replanning")
    print("Up to 922,000 input and 128,000 output tokens each | no local time limit")
    print("First wave", ", ".join(f"{p} {digest(originals[p])[:10]}" for p in IDS))
    print(f"USD {held / 1e6:.6f} for five + up to {SOL_HOLD / 1e6:.6f} protected for Sol")
    print(
        f"Search and replan reserve up to USD {(cost(protocol.search({}), windows) + SOL_HOLD) / 1e6:.6f}"
    )


@contextmanager
def exclusive(folder):
    folder.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(folder / "lock.db", timeout=0)) as lock:
        try:
            lock.execute("BEGIN EXCLUSIVE")
        except sqlite3.OperationalError as exc:
            raise ProblemError("Five-question campaign already active") from exc
        yield


def reserved_cost(log, req):
    measurement = log.result("tokens/" + digest(req)) or {}
    return cost(req, log.manifest["paid_windows"], measured=measurement.get("input_tokens"))


def check(log):
    log.verify()
    m = log.manifest
    if m.get("kind") != KIND or m != manifest(m["originals"], m["baseline"], m["paid_windows"]):
        raise ProblemError("Expected the unchanged five-question protocol and budget")
    for row in log.rows():
        req = log.get(row["request"])
        if row["reserve"] != reserved_cost(log, req) / 1e6:
            raise ProblemError("Reservation mismatch")
        if row["status"] != "ok":
            raise ProblemError(f"{row['slot']} {row['status']}. Inspect receipt. No retry.")
        validate_reply(log.get(row["receipt"]), req, m["paid_windows"])


def validate_reply(reply, req, windows):
    if reply["status"] != "ok" or reply["actual"] != req["model"] or not reply["text"].strip():
        raise ProblemError("Incomplete or unverified generation. No retry.")
    if reply.get("service_tier") not in (None, "", "default"):
        raise ProblemError("Unexpected service tier. Check billing. No new dispatch.")
    searches = reply.get("searches", [])
    if "tools" in req:
        if len(searches) > protocol.WEB_CALLS or not any(
            s.get("status") == "completed" and s["action"].get("type") == "search" for s in searches
        ):
            raise ProblemError("Missing or inconsistent web search receipt. No retry.")
    elif searches:
        raise ProblemError("Unexpected tool use")
    usage = reply.get("usage") or {}
    ceiling = protocol.input_limit(req, windows)
    if not searches:
        ceiling = min(ceiling, protocol.request_bytes(req) + 128)
    for name, bound in (("input_tokens", ceiling), ("output_tokens", req["max_output_tokens"])):
        if name in usage and (type(usage[name]) is not int or not 0 <= usage[name] <= bound):
            raise ProblemError("Usage outside reservation. Inspect billing before proceeding.")


class Pause(Exception):
    pass


class Campaign:
    def __init__(self, log, client):
        self.log = log
        self.windows = log.manifest["paid_windows"]
        self.scheduler = Scheduler(log, client)
        self.stopping = False

    def pause(self, *_):
        if self.stopping:
            raise KeyboardInterrupt
        self.stopping = True
        print("Pausing after in-flight calls. A forced exit can leave unknown charges.", flush=True)

    def remaining(self):
        return BUDGET - sum(round(r["reserve"] * 1e6) for r in self.log.rows())

    def record(self, label, data):
        if self.log.checkpoint(label, data) != data:
            raise ProblemError(f"Changed campaign checkpoint {label}")

    def boundary(self):
        if self.stopping:
            raise Pause

    async def fits(self, req, *, extra=0):
        limit = protocol.input_limit(req, self.windows) - extra
        if limit <= 0:
            return False
        if protocol.request_bytes(safe_input(req)) + 128 <= limit:
            return True
        key = "tokens/" + digest(req)
        saved = self.log.result(key)
        if saved is None:
            self.boundary()
            count = await self.scheduler.client.count_input(req)
            saved = {"input_tokens": count}
            self.record(key, saved)
            print(req["model"], "input tokens", count or "above context limit", flush=True)
        count = saved["input_tokens"]
        return type(count) is int and 0 < count <= limit

    async def prepare_editor(self, packet, *, extra=0):
        """Only superseded assessments may leave the packet. Never shorten current proofs."""
        history = packet["previous"]
        for skip in range(len(history) + 1):
            candidate = {**packet, "previous": history[skip:]}
            if skip:
                candidate["oldest_assessments_omitted"] = skip
            req = protocol.editor(candidate)
            if await self.fits(req, extra=extra):
                return req, skip
        raise ProblemError("Sol handoff too large even without history. Full texts retained.")

    async def call(self, slot, req):
        amount = reserved_cost(self.log, req)
        role = "astra" if req["model"] == PROFESSOR else "sol"
        old = self.log.call(slot)
        if not old:
            if amount > self.remaining():
                raise ProblemError("Insufficient campaign balance")
            if any(r["request"] == digest(req) for r in self.log.rows()):
                raise ProblemError("An identical request is already reserved")
            print(f"{slot} {role} | reserving USD {amount / 1e6:.6f}", flush=True)
        reply = await self.scheduler._dispatch(slot, role, req, amount / 1e6)
        if not old:
            print(
                f"{slot} {reply.status} | USD {self.remaining() / 1e6:.6f} unreserved", flush=True
            )
        validate_reply(reply.model_dump(), req, self.windows)
        return reply.text

    async def attempts(self, prefix, batch):
        # Finish all already-started streams even if one lane fails.
        replies = await asyncio.gather(
            *(self.call(prefix + p, batch[p]) for p in IDS), return_exceptions=True
        )
        for item in replies:
            if isinstance(item, BaseException):
                raise item
        return dict(zip(IDS, replies, strict=True))

    def finish(self, status, message):
        self.record("result/root", {"status": status, "interruption": message})
        print(status, message, flush=True)

    async def run(self):
        check(self.log)
        if self.log.result("result/root"):
            return
        m = self.log.manifest
        originals = prompts = m["originals"]
        history = []
        number = 0
        while True:
            self.boundary()
            number += 1
            prefix = f"round-{number:02d}/"
            saved = self.log.result(prefix + "plan")
            # The plan precedes all five reservations. Replay exactly the admitted ceiling.
            available = self.remaining() if saved is None else saved["available"]
            batch = protocol.wave(prompts, available, self.windows)
            if not batch:
                return self.finish("budget", "Cannot fund another five attempts plus Sol.")
            packet = {
                "root": ERDOS_200,
                "questions": prompts,
                "baseline": m["baseline"],
                "previous": history,
            }
            # Reserve context for all five visible answers at their full output ceilings.
            for p, req in batch.items():
                if not await self.fits(req):
                    raise ProblemError(f"{p} exceeds the Astra context. No new wave dispatched.")
            await self.prepare_editor(
                {**packet, "answers": dict.fromkeys(IDS, "")},
                extra=sum(req["max_output_tokens"] for req in batch.values()),
            )
            self.boundary()
            self.record(
                prefix + "plan",
                {
                    "prompts": prompts,
                    "available": available,
                    "output": batch[IDS[0]]["max_output_tokens"],
                },
            )
            if not saved:
                export(self.log)
            answers = await self.attempts(prefix, batch)
            if not self.log.call(prefix + "synthesis"):
                export(self.log)
            self.boundary()
            packet["answers"] = answers
            for step in ("synthesis", "replan"):
                slot = prefix + step
                req, omitted = await self.prepare_editor(packet)
                self.boundary()
                raw = await self.call(slot, req)
                review = protocol.decision(raw)
                assessment = protocol.assess(review, history, answers)
                self.record(slot, {"review": review, "omitted_prior_rounds": omitted, **assessment})
                if review["state"] == "root_candidate":
                    return self.finish(
                        "candidate", "Unverified root manuscript. Blind review needed."
                    )
                if step == "replan" or not assessment["steer_because"]:
                    break
                export(self.log)
                self.boundary()
                steer = protocol.search(
                    {
                        "root": ERDOS_200,
                        "questions": prompts,
                        "assessment": review,
                        "trigger": assessment["steer_because"],
                    }
                )
                if not self.log.call(prefix + "steering"):
                    if cost(steer, self.windows, planning=True) + SOL_HOLD > self.remaining():
                        return self.finish("budget", "Cannot fund required search and Sol replan.")
                    print(
                        "Routing to literature:", ", ".join(assessment["steer_because"]), flush=True
                    )
                if not await self.fits(steer):
                    raise ProblemError(
                        "Steering input exceeds Astra context. Full report retained."
                    )
                await self.prepare_editor(
                    {**packet, "first_assessment": review, "steering": "", "search_provenance": []},
                    extra=steer["max_output_tokens"],
                )
                self.boundary()
                advice = await self.call(prefix + "steering", steer)
                if not self.log.call(prefix + "replan"):
                    export(self.log)
                self.boundary()
                searches = self.log.get(self.log.call(prefix + "steering")["receipt"])["searches"]
                packet = {
                    **packet,
                    "first_assessment": review,
                    "steering": advice,
                    "search_provenance": searches,
                }
            if assessment["repeats"]:
                return self.finish("stalled", "Repeated tests survived steering. No new dispatch.")
            prompts = protocol.agenda(originals, review)
            self.record(prefix + "next", prompts)
            history.append(review)
            if not self.log.result(f"round-{number + 1:02d}/plan"):
                print(prefix, review["state"], "| lead", review["lead"], flush=True)
                export(self.log)


async def conduct(log, client):
    campaign = Campaign(log, client)
    previous = signal.signal(signal.SIGINT, campaign.pause)
    try:
        await campaign.run()
    except Pause:
        print(f"Paused. Resume with erdos-five --resume {log.id} --live")
    except ProblemError as exc:
        log.checkpoint("blocker", {"reason": str(exc)})
        raise
    finally:
        signal.signal(signal.SIGINT, previous)
        print("Report", export(log), flush=True)


async def launch(a, home=HOME):
    folder = home / KIND
    owner = folder / "parent.json"
    if a.resume:
        with closing(Journal(a.resume, home, readonly=True)) as log:
            if log.manifest.get("kind") != KIND:
                raise ProblemError("Expected a five-question parent")
            print(progress(log))
            if log.result("result/root"):
                print("Closed campaign. No new allocation.")
                return
    else:
        originals, baseline = inputs(home)
        preview(originals, {})
    if not (a.live or a.discover):
        print("Offline only. --live authorizes this continuous campaign.")
        return
    async with Client(wait_for_completion=True) as client:
        if a.discover:
            print("Catalog only", await client.discover_paid(MODELS, timeout=None))
            return
        with exclusive(folder):
            if owner.exists():
                anchor = json.loads(owner.read_bytes())
                if a.resume != anchor["id"]:
                    raise ProblemError(
                        f"Already allocated. Use erdos-five --resume {anchor['id']} --live"
                    )
            elif a.resume:
                raise ProblemError("Missing original budget owner")
            if a.resume:
                with closing(Journal(a.resume, home)) as log:
                    if digest(log.manifest) != anchor["manifest"]:
                        raise ProblemError("Parent manifest changed")
                    check(log)
                    if (
                        await client.discover_paid(MODELS, timeout=None)
                        != log.manifest["paid_windows"]
                    ):
                        raise ProblemError("Paid catalog changed. No new dispatch.")
                    await conduct(log, client)
                return
            windows = await client.discover_paid(MODELS, timeout=None)
            preview(originals, windows)
            with closing(Journal.create(manifest(originals, baseline, windows), home)) as log:
                save(owner, {"id": log.id, "manifest": digest(log.manifest)})
                print("Parent", log.id, "|", log.path / "report" / "index.md", flush=True)
                await conduct(log, client)
