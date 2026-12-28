"""Optional, separately metered Sol work on completed Erdős councils."""

import json
from contextlib import closing

from . import council, erdos_agenda, funding, packets
from .context import pack_paid, paid_limit
from .credentials import ProblemError
from .frontier import FLOOR
from .providers import COUNCIL, ROSTER, SOL, SOL_OUTPUT
from .roles import POLICY
from .scheduler import Scheduler, limits, snapshot
from .solution import partial_fields
from .storage import Journal, digest, encode

PROMPTS = {
    "derive": (
        "Work backwards from the exact prime problem. Choose the most consequential "
        "gap below and prove a stronger implication, with a quantitative error and "
        "the transfer to the target. Show the first loss if blocked. Give a self-contained "
        "argument in at most 8000 UTF-8 bytes so both attempts fit the synthesis."
    ),
    "challenge": (
        "Independently attack the most promising claim with a hostile arithmetic "
        "example or an alternative method. Bypass the signed expansion if possible. "
        "Prove a precise obstruction or remove it. Distinguish rough and prime starts. "
        "Keep the complete argument within 8000 UTF-8 bytes for synthesis."
    ),
    "synthesize": (
        "Recompute the decisive step of both attempts. Return only a JSON object with "
        "five nonempty string fields, at most 1800 characters each. strongest gives "
        "the surviving proposition and limitations, overlap identifies duplicate arguments "
        "and advises what to merge, suspend or reopen, gap identifies a hard missing "
        "implication, priority is one exact principal ID, test gives a discriminating "
        "mathematical test for it. Advice only. Do not grade or close any assignment."
    ),
}


def council_card(item):
    """Pair each unverified proposition with its Kimi evidence, excluding grades and logs."""
    with closing(Journal(item["id"], readonly=True)) as log:
        log.verify()
        m = log.manifest
        if (
            digest(m) != item["digest"]
            or m["kind"] != COUNCIL
            or not m.get("expert_protocol")
            or any(j["problem"] != council.ERDOS_200 for j in m["jobs"])
        ):
            raise ProblemError("Supervision source differs from frozen council")
        scope = m["jobs"][0]["research_memory"]["obligation"]
        card = {k: scope[k] for k in ("id", "definitions", "acceptance")}
        result = log.result("result/" + m["jobs"][0]["id"]) or {}
        if result.get("intent") == "partial" and (fields := partial_fields(result["text"])):
            card["unverified_proposition"] = fields["BEST"]
        card["notes"] = []
        for job in m["jobs"]:
            slot = job["id"] + "/postdoc"
            row = log.call(slot)
            if (
                not row
                or row["role"] != "postdoc"
                or row["status"] != "ok"
                or row["model"] != ROSTER["kimi"]
            ):
                continue
            reply = log.get(row["receipt"])
            request = log.get(row["request"])
            question = json.loads(request["messages"][-1]["content"]).get("original")
            if reply.get("actual") != ROSTER["kimi"] or question != council.ERDOS_200:
                continue
            fields = packets.extract(reply["text"], "", "", "")["fields"]
            note = [
                {f["label"]: f["value"]}
                for f in fields
                if f["label"] in ("CLAIM", "HYPOTHESES", "DERIVATION", "FAILURE", "GAP", "TEST")
            ]
            if {"GAP", "CLAIM"} <= {f["label"] for f in fields}:
                card["notes"].append(note)
        return card


def due(state, models):
    cfg, runs = state["config"], state["runs"]
    if not (cfg.get("expert_protocol") and cfg.get("sol_supervision") and cfg["flags"]):
        return
    used = {key for r in runs for key in r.get("councils", [])}
    size = 1 if cfg.get("expert_protocol") == 2 else 3
    answered = {r.get("source_council") for r in runs if r.get("success")}
    group = [
        r
        for r in runs
        if r["stage"] == "council"
        and r.get("done")
        and r["id"] not in used
        and (size != 1 or r["id"] not in answered)
        and r.get("math", {}).get("author_claim") not in (None, "missing")
    ][:size]
    if len(group) != size:
        return
    reason = state.get("paid_stop") or state.get("paid_unavailable")
    if any(r.get("uncertain") for r in runs):
        reason = "Uncertain paid receipt requires reconciliation"
    if not funding.supervision_batches(cfg, runs):
        reason = "No surplus for three Sol calls after protecting complete exchanges"
    if reason:
        group[-1]["supervision_wait"] = reason
        return
    group[-1].pop("supervision_wait", None)
    cost = cfg["funding"]["sol_cost"]
    i = cfg["flags"].index("--sol-price-ceiling")
    rates = list(map(float, cfg["flags"][i + 1 : i + 3]))
    cap = limits(3, seconds=5400, output=SOL_OUTPUT, reserve=0)
    cap.update(
        input=cfg["funding"].get("input_bytes", funding.PAID_INPUT),
        parallel=1,
        usd=float(3 * funding.usd(cost)),
    )
    if cfg.get("request_seconds"):
        cap["until_stopped_request_seconds"] = cfg["request_seconds"]
    return {
        "kind": "sol_supervision",
        "mode": "live",
        "allow_openai": True,
        "adaptive_context": True,
        "expert_protocol": cfg["expert_protocol"],
        "catalog": snapshot(models),
        "limits": cap,
        "paid_windows": state.get("paid_windows", {}),
        "sol": {"model": SOL, "effort": "xhigh", "rates": rates, "reserve": cost, "calls": 3},
        "jobs": [{"id": "supervision", "problem": council.ERDOS_200}],
        "councils": [r["id"] for r in group],
        "prompts": PROMPTS,
        "record": {
            "original": council.ERDOS_200,
            "established": FLOOR,
            "principal_tests": {
                t[0]: t[1:3]
                for t in (
                    erdos_agenda.SPARSE_TARGET
                    if cfg.get("expert_protocol") == 2
                    else erdos_agenda.HIGH,
                    erdos_agenda.PIVOT,
                    erdos_agenda.CROSS,
                )
            },
            "unverified_councils": [council_card(r) for r in group],
        },
    }


def advice(text):
    try:
        value = json.loads(text)
    except ValueError:
        return
    keys = {"strongest", "overlap", "priority", "gap", "test"}
    if (
        isinstance(value, dict)
        and set(value) == keys
        and all(isinstance(v, str) and v.strip() and len(v) <= 1800 for v in value.values())
        and value["priority"] in erdos_agenda.PRIORITIES
    ):
        return value


async def run(log, client):
    log.verify()
    s = Scheduler(log, client)
    m, plan = log.manifest, log.manifest["sol"]
    x, y = plan["rates"]
    cost = (s.cap["input"] * x + SOL_OUTPUT * y) / 1_000_000
    if not (
        m["kind"] == "sol_supervision"
        and m["mode"] == "live"
        and m["allow_openai"]
        and plan["model"] == SOL
        and plan["effort"] == "xhigh"
        and cost == plan["reserve"] > 0
        and m["prompts"] == PROMPTS
        and m["record"]["original"] == council.ERDOS_200
        and len(set(m["councils"]))
        == len(m["councils"])
        == (1 if m.get("expert_protocol") == 2 else 3)
        and s.cap["calls"] == plan["calls"] == 3
    ):
        raise ProblemError("Unapproved Sol supervision")
    if not any(card["notes"] for card in m["record"]["unverified_councils"]):
        raise ProblemError("No usable Kimi findings for Sol supervision")
    attempts = {}
    for phase, prompt in PROMPTS.items():
        packet = dict(m["record"])
        if phase == "synthesize":
            packet["independent_attempts"] = attempts
        req = {
            "model": SOL,
            "reasoning": {"effort": "xhigh"},
            "store": False,
            "stream": True,
            "max_output_tokens": SOL_OUTPUT,
            "instructions": POLICY + "\n" + prompt,
            "input": encode(packet),
        }
        ceiling = paid_limit(s, SOL, SOL_OUTPUT)
        req = pack_paid(req, ceiling)
        slot = "supervision/" + phase
        if not s.preflight(slot, req, ceiling):
            raise ProblemError("Supervision requires a smaller mathematical record")
        reply = await s._dispatch(slot, "sol", req, cost)
        if reply.status != "ok" or reply.actual != SOL or not reply.text.strip():
            raise ProblemError(f"Sol {phase} incomplete. Further supervision calls stopped")
        attempts[phase] = reply.text
    if not (decision := advice(attempts["synthesize"])):
        raise ProblemError("Malformed Sol advice. No change to the agenda")
    log.checkpoint("advisory", decision)


def record(state, item, log):
    from .report import export

    export(log)
    if decision := log.result("advisory"):
        item["advisory"] = decision
        advice_by_route = state.setdefault("sol_advice", {})
        advice_by_route.pop(decision["priority"], None)
        advice_by_route[decision["priority"]] = {"source": log.id, **decision}


def inherit_advice(path, state, graph=None):
    """Recover mathematical evidence without resuming or charging a paused campaign."""
    import sqlite3
    from pathlib import Path

    from .expert import recover_proposal, unfinished_attempts

    latest = {}
    tested = set()
    paused = {}
    for file in Path(path).parent.glob("*/state.json"):
        if file.parent == path:
            continue
        try:
            old = json.loads(file.read_bytes())
            if old["status"] == "running":
                continue
            for item in old["runs"]:
                if item.get("advice_source") and item.get("done") and item.get("math_checkpoint"):
                    tested.add(item["advice_source"])
                if (
                    old["status"] == "paused"
                    and (
                        item["stage"] == "council"
                        or (graph is not None and item["stage"] == "exchange")
                    )
                    and not item.get("done")
                ):
                    with closing(Journal(item["id"], readonly=True)) as log:
                        log.verify()
                        if digest(log.manifest) != item.get("digest"):
                            raise ProblemError("Paused child manifest mismatch")
                        if item["stage"] == "exchange":
                            if receipt := recover_proposal(graph, log):
                                state.setdefault("recovered_proposals", {})[log.id] = receipt
                            continue
                        for note in unfinished_attempts(log):
                            key = (note["route"], note["author"])
                            if note["finished"] > paused.get(key, {}).get("finished", 0):
                                paused[key] = {
                                    **note,
                                    "argument": log.get(note["receipt"])["text"],
                                }
                if (
                    item["stage"] != "supervision"
                    or not item.get("done")
                    or not item.get("advisory")
                ):
                    continue
                with closing(Journal(item["id"], readonly=True)) as log:
                    log.verify()
                    m = log.manifest
                    row = log.call("supervision/synthesize")
                    if not (
                        digest(m) == item["digest"]
                        and m["kind"] == "sol_supervision"
                        and m["record"]["original"] == council.ERDOS_200
                        and row
                        and row["model"] == SOL
                        and row["status"] == "ok"
                    ):
                        continue
                    receipt = log.get(row["receipt"])
                    decision = advice(receipt["text"])
                    if not (
                        receipt["actual"] == SOL
                        and decision
                        and decision == log.result("advisory") == item["advisory"]
                    ):
                        continue
                    key = decision["priority"]
                    if row["finished"] > latest.get(key, (0,))[0]:
                        latest[key] = (row["finished"], {"source": log.id, **decision})
        except (OSError, ValueError, TypeError, KeyError, sqlite3.Error, ProblemError):
            state.setdefault("advice_unavailable", []).append(file.parent.name)
    state["sol_advice"] = {
        item["priority"]: item for _, item in sorted(latest.values(), key=lambda pair: pair[0])
    }
    state["prior_advice_tests"] = sorted(tested)
    state["paused_attempts"] = list(paused.values())
