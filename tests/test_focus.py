import asyncio
import json
from contextlib import closing

import pytest
from test_collaboration import TASKS, Group, read
from test_evidence import graph_with, proposal, state
from test_workflows import PASS, Script

from melvyna import ladder, tasks
from melvyna.credentials import ProblemError
from melvyna.impact import impact
from melvyna.planning import parser, solve_manifest
from melvyna.providers import PROFESSOR, Receipt
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal, digest
from melvyna.workflows import execute


def focused(roster, amount=20):
    for model in roster.values():
        model.supported_reasoning_efforts = ["low", "high"]
    args = parser().parse_args(
        [
            "solve",
            "examples/erdos200/screened-starts.md",
            "--blocker",
            "examples/erdos200/screened-starts.json",
            "--effort",
            "low",
            "--allow-openai",
            "--usd",
            str(amount),
            "--price-ceiling",
            "16",
            "60",
            "--sol-price-ceiling",
            "4",
            "15",
        ]
    )
    return solve_manifest(args, roster)


class Attempts(Group):
    def __init__(self, distinct=True):
        super().__init__([Receipt(status="ok", actual=PROFESSOR, text=json.dumps(TASKS))])
        self.distinct = distinct

    async def generate(self, payload, **kwargs):
        if "messages" in payload:
            system = payload["messages"][0]["content"]
            if "Work backwards" in system or "Independently try to refute" in system:
                return Receipt(
                    status="ok",
                    actual=payload["model"],
                    text="Attempt " + str(self.distinct and "Work backwards" in system),
                )
        return await super().generate(payload, **kwargs)


def test_direct_blocker(tmp_path, roster):
    with pytest.raises(ProblemError, match="reservations"):
        focused(roster, 10)
    with closing(Journal.create(focused(roster), tmp_path)) as log:
        client = Attempts()
        asyncio.run(execute(Scheduler(log, client)))
        assert log.call("consult"), log.result("result/research")
        assert client.kimi == client.sol == 1
        assert sum(r["reserve"] for r in log.rows()) == pytest.approx(10.20)
        assert read(log, "research/strategy")["obstruction"] == log.manifest["blocker"]
        assert len(read(log, "research/postdoc")["attempts"]) == 2
        assert set(read(log, "research/1/referee_a")) == {"original", "manuscript"}
        assert read(log, "research/1/referee_a") == read(log, "research/1/referee_b")
        assert log.result("result/research")["status"] == "candidate_proof"
        asyncio.run(execute(Scheduler(log, client)))
        assert client.kimi == client.sol == 1


def test_same_attempt_cannot_unlock_consultation(tmp_path, roster):
    with closing(Journal.create(focused(roster), tmp_path)) as log:
        asyncio.run(execute(Scheduler(log, Attempts(False))))
        assert log.call("research/postdoc")
        assert not any(r["reserve"] for r in log.rows())
        assert log.call("research/author")


def test_compact_blind_comparison_and_impact(tmp_path, roster):
    assert parser().parse_args(["bench", "ladder"]).compact
    assert not parser().parse_args(["bench", "ladder", "--expanded"]).compact
    for model in roster.values():
        model.supported_reasoning_efforts = ["high"]
    rows = [{"problem_id": "q", "domain": "qe", "problem": "Prove the square inequality."}]
    m = ladder.plan(roster, rows, count=1, version=11)
    assert ladder.validate({"plan": m, "digest": digest(m)}, roster, rows) == m
    assert m["limits"]["calls"] == 18
    with closing(Journal.create(m, tmp_path)) as log:
        asyncio.run(execute(Scheduler(log, Script())))
        assert read(log, "q-solo/author") == {"original": rows[0]["problem"]}
        assert set(read(log, "q-team/author")["evidence"]) == {
            "strategy",
            "skeptic",
            "bridge",
            "countermodel",
        }
        for role in ("bridge", "countermodel"):
            assert set(read(log, "q-team/team/" + role)["evidence"]) == {"strategy", "skeptic"}
        assert log.result("result/q-solo")["status"] == "disputed"
        assert log.result("result/q-team")["status"] == "candidate_proof"
        assert not log.call("q-team/team/cleaner")
        assert not log.call("q-solo/1/repair")
        assert len(log.rows()) == 14
    stats = impact([log.id], tmp_path)
    assert stats["total"]["calls"] == 14
    reviewers = stats["reviewers_by_scope"]["claimed_complete"]
    assert len(reviewers) == 2
    assert all(
        r["objections"] == 2 and r["objection_fraction"] == 0.6667 for r in reviewers.values()
    )
    assert stats["review_pairs"]["claimed_complete"] == {
        "matched": 3,
        "both_flag": 2,
        "both_pass": 1,
    }
    assert stats["handoffs"]["included_notes"] == 4
    with pytest.raises(ProblemError, match="Repeated"):
        impact([log.id, log.id], tmp_path)


@pytest.mark.parametrize("wrong_model", [False, True])
def test_uncertain_or_missing_review_never_rewrites_or_passes(tmp_path, roster, wrong_model):
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]

    class Review(Script):
        async def generate(self, payload, **kw):
            if "VERDICT:" in payload["messages"][0]["content"]:
                if payload["model"] == seats["referee_a"]:
                    return Receipt(status="ok", text=PASS, actual=payload["model"])
                return Receipt(
                    status="ok",
                    text=PASS if wrong_model else PASS.replace("NONE", "NONE. Extra prose."),
                    actual=seats["author"] if wrong_model else payload["model"],
                )
            return await super().generate(payload, **kw)

    args = parser().parse_args(
        ["solve", "examples/squares/problem.md", "--team", "--effort", "low"]
    )
    m = solve_manifest(args, roster)
    seats = m["jobs"][0]["seats"]
    assert m["limits"]["calls"] == 15
    with closing(Journal.create(m, tmp_path)) as log:
        asyncio.run(execute(Scheduler(log, Review())))
        assert log.result("result/research")["status"] == (
            "unreviewed" if wrong_model else "disputed"
        )
        assert not log.call("research/1/repair")
    result = impact([log.id], tmp_path)
    counts = result["review_requests"]["claimed_complete"]
    assert counts["calls"] == 2 and counts["usable"] == (1 if wrong_model else 2)
    assert (
        result["review_pairs"]["claimed_complete"][
            "unpaired_packets" if wrong_model else "no_flag_uncertain"
        ]
        == 1
    )


def test_persist_on_one_assignment_until_repeat_limit():
    from melvyna.campaign_index import overview

    data = state()
    data["config"]["closure_first"] = 1
    graph = graph_with([proposal(i) for i in range(4)])
    tasks.register(data, graph)

    def active():
        return [k for k, t in data["tasks"].items() if t["queue"] == "active"]

    (first,) = active()
    assert overview(data)["priority"]["id"] == first
    for index in (1, 2):
        m = {"jobs": []}
        tasks.assign(data, graph, m)
        assert m["assignment"] == first
        record = tasks.load(data["tasks"][first])
        data["tasks"][first] = tasks.transition(
            record, "attempt", "open", run=str(index)
        ).model_dump()
        tasks.rebalance(data, graph)
    (second,) = active()
    assert first != second
    assert overview(data)["priority"]["id"] == second
    assert data["tasks"][first]["work_state"] == "blocked"
    assert data["tasks"][first]["mathematical_disposition"] == "open"
