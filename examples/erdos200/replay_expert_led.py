"""Size the December 27 handoffs with verified private evidence. No provider or writes."""

import json
from contextlib import closing
from copy import deepcopy

from melvyna import council, expert
from melvyna.autonomous import ROOT
from melvyna.campaign import opening_request
from melvyna.context import paid_limit, request_bytes, restore_input
from melvyna.credentials import ProblemError
from melvyna.domain import Blocker
from melvyna.erdos_brief import compact_for_paid, omit_uncited_search
from melvyna.providers import PROFESSOR, PROFESSOR_MAX, ROSTER
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal, digest

CAMPAIGN = "489ab72fb1744a9f"
EXCHANGE = "59e8353b9bb040dc"


def check(condition, message):
    if not condition:
        raise ProblemError(message)


def replay(parent, log):
    m = log.manifest
    job = m["jobs"][0]
    check(job["problem"] == council.ERDOS_200, "Different target")
    scheduler = Scheduler(log, None)
    slot = "research/sol/develop"
    context = log.result("context/" + slot)
    check(not log.call(slot) and not log.call("consult") and not context["fits"], "Wrong stop")
    saved = log.get(log.result("packing/" + slot)["undelivered"])
    size = request_bytes(scheduler.sol_request(saved))
    check(size == context["request_bytes"], "Original Sol serialization changed")
    trimmed = deepcopy(saved)
    trimmed["research_memory"] = omit_uncited_search(saved["research_memory"], saved["findings"])
    new = scheduler.sol_request(trimmed)
    check(restore_input(new["input"]) == trimmed, "Lossy Sol packing")
    proof = saved["research_memory"]["proof_packet"]
    check(trimmed["research_memory"]["proof_packet"] == proof, "Changed proof")
    print(f"Sol preflight {size:,} / {context['limit_bytes']:,} bytes")
    print(f"Sol after removing unused search metadata {request_bytes(new):,} bytes")

    # Project only the mandatory findings of a direct exchange. The old Kimi
    # reply is a size sample. Its original prompt and effort do not qualify it
    # for a new consultation. No decisions, journals or reservations are created.
    blocker = Blocker.model_validate(m["blocker"])
    routes = expert.tested_routes(parent, m["blocker"], job["seats"]["author"])
    row = log.call("research/postdoc")
    reply = log.get(row["receipt"])
    check(
        row["status"] == "ok"
        and row["model"] == reply["actual"] == ROSTER["kimi"]
        and log.result("diagnosis")["opinion"] == reply["text"],
        "Missing postdoc response",
    )
    findings = {slot: route["text"] for slot, route in routes.items()}
    findings[row["slot"]] = reply["text"]
    memory = deepcopy(job["research_memory"])
    # The first team builds and the second tests in the new pair. The chosen
    # response moves to mandatory findings. Retain the original joint draft
    # and the second team's test as possible dependencies during packing.
    memory["student_developments"] = {
        key: text
        for key, text in memory["student_developments"].items()
        if key in ("panel01/2/repair", "panel02/postdoc_tester")
    }
    evidence = {**m["council_parent"]["notes"], **findings}
    packed = compact_for_paid(memory, evidence, clear_search=True)
    prior = {
        "original": job["problem"],
        "rounds": [],
        "question": blocker.question,
        "research_memory": packed,
        "findings": findings,
    }
    request = scheduler.professor_request(blocker, PROFESSOR_MAX, prior)
    check(
        restore_input(request["input"]) == {"blocker": m["blocker"], "prior_waves": prior},
        "Lossy Astra packing",
    )
    check(packed["proof_packet"] == proof, "Changed selected proof")
    maximum = paid_limit(scheduler, PROFESSOR, PROFESSOR_MAX)
    projected = request_bytes(request)
    print(f"Projected minimum Astra request {projected:,} / {maximum:,} bytes")
    print("Original proof and all three findings recovered exactly. Dispatch remains untested.")
    check(request_bytes(new) <= context["limit_bytes"] and projected <= maximum, "Still too large")


def main():
    state = json.loads((ROOT / CAMPAIGN / "state.json").read_bytes())
    expected = {r["id"]: r["digest"] for r in state["runs"]}
    with closing(Journal(state["runs"][0]["id"], readonly=True)) as opening:
        opening.verify()
        check(digest(opening.manifest) == expected[opening.id], "Opening manifest mismatch")
        event = next(r for r in state["runs"] if r["stage"] == "supervision")
        with closing(Journal(event["id"], readonly=True)) as advisory:
            advisory.verify()
            advice = advisory.result("advisory")
            check(
                digest(advisory.manifest) == expected[advisory.id] and advice == event["advisory"],
                "Historical advice changed",
            )
            advice = {**advice, "source": advisory.id}
        limit = opening.manifest["opening_input"]
        research = expert.opening_evidence(
            opening.manifest["opening_research"],
            {"sol_advice": {advice["priority"]: advice}},
            limit,
        )
        size = request_bytes(opening_request(council.ERDOS_200, research)) + 128
        check(
            size <= limit and research.get("unverified_sol_test") == advice, "Opening lost advice"
        )
        print(
            f"Projected opening with the new estimates and Sol advice {size:,} / {limit:,} bytes including guard"
        )
    with (
        closing(Journal(EXCHANGE, readonly=True)) as log,
        closing(Journal(log.manifest["council_parent"]["run"], readonly=True)) as parent,
    ):
        for source in (log, parent):
            source.verify()
            check(digest(source.manifest) == expected[source.id], "Manifest mismatch")
        replay(parent, log)


if __name__ == "__main__":
    main()
