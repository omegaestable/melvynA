import asyncio
import json
from contextlib import closing
from math import gcd, isqrt, prod

import httpx
import pytest

from melvyna import (
    autonomous,
    campaign,
    cli,
    council,
    endpoint_scan,
    erdos_brief,
    funding,
    native,
    packets,
)
from melvyna.credentials import ProblemError
from melvyna.director import prepare
from melvyna.providers import ROSTER
from melvyna.storage import Journal, digest, encode
from melvyna.theory import Theory


def config(*args):
    return autonomous.options(
        cli.parser().parse_args(["autonomous", "--erdos-200", "--continuous", *args])
    )


def test_exact_scan_independent_small_cases_and_first_hit():
    def prime(n):
        return n >= 2 and all(n % p for p in range(2, isqrt(n) + 1))

    for k, total, short, square, actual in endpoint_scan.rows()[:4]:
        q = prod(p for p in range(2, k + 1) if prime(p))
        x = (k - 1) * q
        terms = [
            [m - j * q for j in range(1, k)]
            for m in range(5 * x // 4 + 1, 7 * x // 4 + 1)
            if prime(m)
        ]
        assert len(terms) == total
        for cutoff, result in ((2 * k, short), (k * k, square)):
            primes = [p for p in range(k + 1, cutoff + 1) if prime(p)]
            assert sum(all(n % p for p in primes for n in row) for row in terms) == result
        assert sum(all(map(prime, row)) for row in terms) == actual
    m, q = 627947, 30030
    assert prime(m) and 5 * 12 * q < 4 * m <= 7 * 12 * q
    assert m - q == 461 * 1297 and m - 3 * q == 173 * 3109
    assert min(p for p in range(2, 174) if any((m - j * q) % p == 0 for j in range(1, 13))) == 173
    assert endpoint_scan.rows()[6] == [13, 13636, 538, 1, 0]


def test_slab_against_divisor_search():
    seen = {(r["k"], r["i"]) for n in range(88) for r in endpoint_scan.controls(n)[:1]}
    assert len(seen) == 88
    for k in (7, 8, 13):
        for i in (0, 10):
            table = endpoint_scan.slab(k, i)
            q = table["Q"]
            lo, hi = table["integer_interval"]
            units = {r for r in range(q) if gcd(r, q) == 1}
            for power in (2, 8):
                # Generate products directly, without a primality test.
                covered = {
                    u * w % q
                    for u in range(2, min(k**power, isqrt(hi)) + 1)
                    for w in range(max(u, (lo + u - 1) // u), hi // u + 1)
                }
                missing = sorted(units - covered)
                assert len(missing) == table["uncovered"][f"k^{power}"]
                assert missing[:3] == table["first_uncovered"][f"k^{power}"]


def test_standard_cpu_control_isolated(tmp_path, monkeypatch):
    async def no_wait(_):
        pass

    monkeypatch.setattr(native.asyncio, "sleep", no_wait)
    records = [
        {"kind": "tool_call", "name": "python", "call_id": "c"},
        {"kind": "tool_result", "call_id": "c"},
        {"kind": "model_call", "served_by": native.MODEL, "finish_reason": "stop"},
        {"kind": "assistant", "text": encode(endpoint_scan.rows())},
        {"kind": "turn_complete"},
    ]

    def respond(req):
        route = req.url.path.split("/")[-1]
        payload = json.loads(req.content)
        if route == "chat_say":
            assert json.loads(payload["text"]) == endpoint_scan.PROBE
            assert payload["reasoning_mode"] == "standard" and "subagent_model" not in payload
        return httpx.Response(
            200,
            json={
                "orgs": {"orgs": [{"name": "Costa Rica", "id": "t"}]},
                "model_catalog": {
                    "models": [{"id": native.MODEL, "reasoning": ["high"]}],
                    "busy_swarm_models": [],
                    "swarm_models": [],
                    "max_subagents": 4,
                },
                "project_create": {
                    "name": "p",
                    "display_name": payload.get("display_name"),
                    "private": True,
                },
                "chat_create": {"session": "s"},
                "chat_say": {"message_id": "id"},
                "session_history": {"records": [dict(r, seq=i) for i, r in enumerate(records)]},
            }[route],
        )

    asyncio.run(
        native.wave(
            [endpoint_scan.PROBE],
            numerical=True,
            effort="high",
            seconds=180,
            transport=httpx.MockTransport(respond),
            key_loader=lambda _: "fake",
            root=tmp_path,
        )
    )
    row = json.loads(next(tmp_path.glob("native/*/0.json")).read_bytes())
    assert endpoint_scan.compare(row) == {
        "status": "coordinator_answer",
        "execution_tool_observed": True,
        "exact_match": True,
    }
    row.update(answer="[]", records=records[2:])
    assert not endpoint_scan.compare(row)["exact_match"]
    assert not endpoint_scan.compare(row)["execution_tool_observed"]
    with pytest.raises(ProblemError):
        asyncio.run(native.wave([{"task": "another"}], numerical=True, seconds=180))


def test_informed_followup_and_memory(tmp_path, roster):
    # Theory inherits sibling campaigns. Keep unrelated pytest runs out of scope.
    tmp_path = tmp_path / "campaigns" / "current"
    tmp_path.mkdir(parents=True)
    for model in roster.values():
        model.supported_reasoning_efforts = ["low", "high"]
    cfg = config("--until-stopped", "--request-seconds", "2400")
    state = {"config": cfg, "runs": [{"stage": "council"}] * 3, "tasks": {}}
    with closing(Theory(tmp_path)) as graph:
        graph.inherit()
        m, _ = prepare(tmp_path, state, roster, graph)
        author = m["pool"][1]
        note = graph.add(
            "candidate",
            "A precise inequality",
            owner=author,
            source="run/postdoc",
            gap="Prove the exceptional set is empty uniformly in k.",
            experiment="Use two adjacent bins.",
            derivation="CLAIM: A precise inequality\nDERIVATION: conditioned on a moment estimate",
            model=ROSTER["kimi"],
            role="postdoc",
            obligation="slab-exceptions",
        )
        assert not graph.followups(m["pool"][0])
        assert graph.prior_visits() == {"slab-exceptions": ["run"]}
        assert graph.prior_visits(manuscripts_only=True) == {}
        plan, _ = prepare(tmp_path, state, roster, graph)
        assert plan["parent_test"]["claim"] == note
        assert plan["limits"]["calls"] == 27 and plan["postdoc_effort"] == "high"
        assert plan["limits"]["until_stopped_request_seconds"] == 2400
        assert (
            plan["jobs"][0]["research_memory"]["unverified_parent"]["parent"] == "slab-exceptions"
        )
        with closing(Journal.create(plan, tmp_path)) as log:
            packets.record(state, log)
            packets.record(state, log)
            ledger = state["obligations"][plan["obligation"]]
            assert len(ledger["history"][log.id]["unreturned"]) == 16 and ledger["visits"] == 1
        assert note in graph.recent()
        graph.invalidate(note, "false premise")
        assert not graph.followups(author) and note not in graph.recent()
        old = campaign.opening_request(council.ERDOS_200)
        assert json.loads(old["input"]) == {"original": council.ERDOS_200}
        assert (
            erdos_brief.bibliography({"status": "unavailable", "leads": []})["search"]["status"]
            == "unavailable"
        )
    with pytest.raises(ProblemError):
        config("--request-seconds", "360")


def test_cited_hand_off_and_residual_sol_allocation():
    memory = {
        "student_developments": {"a/test": "retain", "b/test": "x" * 10000},
        "active_assignment": {"id": "keep"},
        "previous_professor": {"proof": "whole"},
    }
    compact = erdos_brief.compact_for_paid(memory, ["USES: a/test"])
    assert compact["student_developments"] == {"a/test": "retain"}
    assert compact["previous_professor"] == memory["previous_professor"]
    assert compact["omitted_background_sha256"]["b/test"] == digest("x" * 10000)
    memory["student_developments"]["a/test"] = "USES: b/test"
    assert erdos_brief.compact_for_paid(memory, ["USES: a/test"]) == memory
    cfg = config(
        "--allow-openai",
        "--usd",
        "100",
        "--blocker",
        "examples/erdos200/weighted.json",
        "--price-ceiling",
        "16",
        "60",
        "--sol-price-ceiling",
        "4",
        "15",
        "--professor-first",
        "--professor-waves",
        "7",
    )
    sol = funding.plan(cfg, [], eligible=False)
    assert "--price-ceiling" not in sol["flags"] and "--sol-price-ceiling" in sol["flags"]
    assert funding.plan(cfg, [{"reserved": 99, "charges": {}}]) is None
