"""Rebuild blocked consultations locally. No client, billable action or journal write."""

import json
from contextlib import closing
from types import SimpleNamespace

from melvyna import council, erdos_agenda, threads
from melvyna.autonomous import ROOT
from melvyna.context import paid_limit, request_bytes, restore_input
from melvyna.credentials import ProblemError
from melvyna.providers import PROFESSOR, PROFESSOR_MAX, ROSTER, SOL
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal, digest
from melvyna.workflows import Exchange


def councils():
    """Compare syntax and same-side evidence only. No new claim of eligibility."""
    path = ROOT / "13037b0aee714705" / "state.json"
    for item in json.loads(path.read_bytes())["runs"]:
        if item["stage"] != "council" or not item.get("done"):
            continue
        with closing(Journal(item["id"], readonly=True)) as log:
            log.verify()
            if digest(log.manifest) != item["digest"] or any(
                j["problem"] != council.ERDOS_200 for j in log.manifest["jobs"]
            ):
                raise ProblemError("Council does not match parent")
            view = SimpleNamespace(
                manifest={**log.manifest, "expert_protocol": 1},
                result=log.result,
                call=log.call,
                get=log.get,
            )
            author = next(iter(council.assignments(view.manifest).values()))["author"]
            gap, _ = threads.candidate(view, author)
            yield (
                log.id,
                item["math"]["author_claim"],
                erdos_agenda.summary(view)["author_claim"],
                bool(gap),
            )


def replay(log):
    log.verify()
    old = log.result("context/consult")
    if not old or old["fits"] or log.call("consult"):
        raise ProblemError("Expected an undelivered Astra preflight")
    m = {**log.manifest, "expert_protocol": 1}
    diagnosis = log.result("diagnosis/sol") or {}
    if not (diagnosis.get("confirmed") and diagnosis["packet"] == digest(m["blocker"])):
        raise ProblemError("Missing matching Kimi diagnosis")
    # Exchange writes planning checkpoints. Give it a disposable in-memory view.
    projection = SimpleNamespace(
        manifest=m,
        limits=m["limits"],
        rows=list,
        checkpoint=lambda _, v: v,
    )
    s = Scheduler(projection, None)
    exchange = Exchange(s, m["jobs"][0])
    required = {
        "research/postdoc": ROSTER["kimi"],
        "research/sol/develop": SOL,
        "research/sol/strengthen": SOL,
        "research/postdoc/sol": ROSTER["kimi"],
    }
    for slot in ("research/strategy", "research/skeptic", *required):
        record = log.result("memory/" + slot)
        row = log.call(slot)
        if not record or not row or row["status"] != "ok":
            raise ProblemError("Missing source for " + slot)
        receipt = log.get(row["receipt"])
        if (
            receipt["actual"] != required.get(slot, exchange.author)
            or receipt["text"] != record["text"]
        ):
            raise ProblemError("Unverified source for " + slot)
        exchange.board.notes[slot] = record
    exchange.recent = list(required)
    prior = exchange.briefing(1, PROFESSOR_MAX)
    request = s.professor_request(exchange.blocker, PROFESSOR_MAX, prior)
    decoded = restore_input(request["input"])
    if decoded != {"blocker": m["blocker"], "prior_waves": prior} or any(
        prior["findings"][slot] != exchange.board.notes[slot]["text"] for slot in required
    ):
        raise ProblemError("Round trip changed required mathematics")
    if prior["research_memory"].get("proof_packet") != m["jobs"][0]["research_memory"].get(
        "proof_packet"
    ):
        raise ProblemError("Selected proof packet changed")
    return old["request_bytes"], request_bytes(request), paid_limit(s, PROFESSOR, PROFESSOR_MAX)


if __name__ == "__main__":
    print("council recorded_claim projected_claim paired_evidence")
    for row in councils():
        print(*row)
    print("exchange original_bytes rebuilt_bytes limit")
    for rid in ("5470f64661ab407f", "6c16e9a9300642f6", "de8420f2b8504f59"):
        with closing(Journal(rid, readonly=True)) as log:
            print(rid, *replay(log))
