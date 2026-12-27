import asyncio
import json
import math
from contextlib import closing
from types import SimpleNamespace

import pytest
from test_swarm import Agents
from test_workflows import PASS

from melvyna import council, director, frontier, tasks, threads
from melvyna.campaign_index import journal_index, rebuild
from melvyna.collaboration import HandoffFull
from melvyna.context import request_bytes
from melvyna.credentials import ProblemError
from melvyna.providers import Receipt
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal, digest, save
from melvyna.theory import Theory


def proposal(i=0):
    return {
        "id": f"test-{i}",
        "question": f"Prove the implication for all j <= {i}.",
        "expected_evidence": "Derive the bound uniformly in the stated domain.",
        "why_decisive": "This removes the only exceptional set.",
        "parent_gap": "The exceptional pairs remain uncontrolled.",
        "implication": "An empty exceptional set yields the bound.",
        "necessity": "sufficient",
        "distinct_from": "Disjoint endpoint range.",
    }


def state():
    return {
        "evidence_protocol": 1,
        "status": "running",
        "deadline": None,
        "tasks": {},
        "runs": [],
        "config": {
            "institution": True,
            "continuous": True,
            "expanded": True,
            "gap": None,
            "students": 40,
            "panels": 2,
            "parallel": 4,
            "usd": 0,
        },
    }


def graph_with(proposals):
    entries = [
        {
            "run": "old",
            "receipt": digest(i),
            "claim": f"c-{i}",
            "author": "worker",
            "slot": "consult",
            "brief": {"summary": "Tests", "tasks": [p]},
        }
        for i, p in enumerate(proposals)
    ]
    return SimpleNamespace(interventions=lambda: entries, get=lambda key: {"status": "open"})


@pytest.mark.parametrize(
    "status", ["open", "review required", "resolved", "refutation reported", "stale", "duplicate"]
)
def test_legacy_projection_preserves_links_without_inventing_reviews(status):
    old = {
        "thread": "source",
        "task": proposal(),
        "status": status,
        "owner": "Kimi",
        "attempts": ["run"],
        "local_reviews": [{"version": "old"}],
    }
    data = {**state(), "tasks": {"a": old}, "threads": {"source": {"claim": "parent"}}}
    projected = director.dashboard(data)["assignments"]["a"]
    assert old["status"] == status and "work_state" not in old
    assert (
        projected["source_claim"] == "parent" and projected["local_reviews"] == old["local_reviews"]
    )
    assert projected["mathematical_disposition"] == (
        status if status in ("stale", "duplicate") else "open"
    )
    assert not projected["reviewer_families"]
    tasks.migrate(data)
    saved = json.dumps(data)
    tasks.migrate(data)
    assert json.dumps(data) == saved


def test_proof_first_campaign(tmp_path, roster):
    from melvyna import swarm

    data = state()
    data["config"].update(informed=True, focused=True, students=16)
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    with closing(Theory(tmp_path)) as graph:
        graph.inherit()
        plan, stage = director.prepare(tmp_path, data, roster, graph)
    assert stage == "council" and plan["obligation"] == "positive-multiplier-exclusion"
    for job in plan["jobs"]:
        assert "experimentalist" not in job["specialist_roles"]
        assert not job["research_memory"]["slab_controls"]
        assert "Prioritize rigorous proof" in job["focus"]
    busy = {name: {"visits": 100} for _, entries in swarm.TRACKS.values() for name, _ in entries}
    busy.pop("Exact experiments")
    assert swarm.choose(busy, 100, proof_first=True)[0] != "computation"


def test_proposals_and_limited_attempts():
    data = state()
    items = [proposal(i) for i in range(6)]
    items[2]["necessity"] = "necessary"
    graph = graph_with([*items, {**items[0], "id": "alias"}, {**proposal(8), "distinct_from": ""}])
    threads.register(data, graph)
    threads.register(data, graph)
    rows = data["tasks"]
    assert len(rows) == 8
    assert sum(row["queue"] == "active" for row in rows.values()) == tasks.CAPACITY
    assert list(rows.values())[6]["mathematical_disposition"] == "duplicate"
    assert list(rows.values())[7]["triage"]
    m = {"jobs": [{"team": i, "group": "math"} for i in ("a", "b")]}
    threads.assign(data, graph, m)
    tid = m["assignment"]
    threads.assign(data, graph, m)
    assert len(m["task_contracts"]) == 1 and set(rows[tid]["teams"]) == {"a", "b"}
    assert rows[tid]["task"] == items[2]
    t = tasks.load(rows[tid])
    for i in range(tasks.ATTEMPTS):
        t = tasks.transition(
            t,
            "attempt",
            "local computation",
            run=f"run-{i}",
            slots=["author"],
            evidence_state="computation",
            artifact=digest(i),
        )
    rows[tid] = t.model_dump()
    tasks.rebalance(data, graph)
    blocked = tasks.load(rows[tid])
    assert blocked.work_state == "blocked" and list(rows.values())[4]["queue"] == "active"
    assert blocked.artifact == digest(1) and blocked.slots == ["author"]
    with pytest.raises(ProblemError):
        tasks.transition(blocked, "retest", "same", next_test=blocked.next_test)
    repeat = tasks.transition(
        blocked, "retest", "new test", next_test="Compute the exact tail for j=5"
    )
    assert repeat.attempt_base == 2 and repeat.attempts == ["run-0", "run-1"]
    graph.get = lambda key: {"status": "corrected"}
    tasks.rebalance(data, graph)
    assert rows[tid]["mathematical_disposition"] == "stale" and rows[tid]["artifact"] == digest(1)


def test_interrupted_exchange_missing_coverage_and_no_replay(tmp_path):
    data = state()
    graph = graph_with([proposal()])
    threads.register(data, graph)
    tid = next(iter(data["tasks"]))
    m = {
        "jobs": [{"id": "research"}],
        "limits": {"input": 9000, "parallel": 1, "seconds": 120, "calls": 1},
    }
    with closing(Journal.create(m, tmp_path)) as log:
        log.reserve("research/postdoc", "postdoc", {"model": "model"})
        item = {"id": log.id, "stage": "exchange", "assignment": tid}
        threads.account(data, item, log)
        threads.account(data, item, log)
        t = data["tasks"][tid]
        assert item["coverage_errors"] == [tid] and t["work_state"] == "blocked"
        assert t["slots"] == ["research/postdoc"] and not t["attempts"]
        assert t["mathematical_disposition"] == "open"


@pytest.mark.parametrize(
    ("vote", "expected"),
    [
        ("RESOLVED", "resolved_for_scope"),
        ("REFUTED", "refuted_for_scope"),
        ("OPEN", "open"),
        ("missing", "open"),
        ("gap", "open"),
        ("full", "open"),
        ("drift", "open"),
    ],
)
def test_scoped_lifecycle(tmp_path, monkeypatch, roster, vote, expected):
    monkeypatch.chdir(tmp_path)
    data = state()
    data["config"]["informed"] = True
    p = {
        **proposal(),
        "id": "late-band-whole-correlation",
        "question": "Does any convex average change the indicator approximation error bound?",
        "expected_evidence": "Prove preservation for every finite convex combination.",
    }
    graph = graph_with([p])
    threads.register(data, graph)
    tid = next(iter(data["tasks"]))
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    with closing(Theory(tmp_path)) as theory:
        theory.inherit()
        theory.interventions = graph.interventions
        original = theory.get
        theory.get = lambda key: graph.get(key) if key == "c-0" else original(key)
        data["runs"] = [{"id": "mock", "stage": "council", "done": True}]
        m, stage = director.prepare(tmp_path, data, roster, theory)
        assert m["assignment"] == tid
    packets = []

    class Pair(Agents):
        version = 0

        async def generate(self, payload, **kwargs):
            system, user = [v["content"] for v in payload["messages"]]
            if (
                system in (m["solution"]["author"], m["solution"]["repair"])
                or "Include assignment ID" in system
            ):
                self.version += 1
                disposition = "REFUTED" if vote == "REFUTED" else "RESOLVED"
                text = (
                    "STATUS: PARTIAL\nBEST: Every finite convex average retains the error bound.\n"
                    "DERIVATION: By the triangle inequality the weighted sum of errors is "
                    "at most the common bound times the sum of the weights, which is one.\n"
                    f"TASK {tid}: {disposition} The bound is preserved.\nSTRENGTH: unchanged\n"
                    f"GAP: No pointwise exclusion follows.\nTEST: Test positive multiplier {self.version}."
                )
                if vote == "full":
                    text = f"STATUS: PROOF\nSynthetic full control\n% TASK {tid}: OPEN Independent route."
                if vote == "drift" and self.version > 1:
                    text = text.replace("the error bound.", "L(N) <= (2+o(1)) log N.")
            elif system == m["solution"]["breakthrough"]:
                text = "Use the triangle inequality."
            elif "VERDICT:" in system:
                packets.append(json.loads(user))
                if len(packets) == 2 and vote == "missing":
                    return Receipt(status="unknown", error="timeout")
                text = f"ACCEPTANCE: {vote if vote in ('OPEN', 'REFUTED') else 'RESOLVED'}\n" + PASS
                if vote == "gap":
                    text = text.replace("PASS", "GAP")
                if vote == "full":
                    text = PASS
            else:
                return await super().generate(payload, **kwargs)
            return Receipt(status="ok", text=text, actual=payload["model"])

    with closing(Journal.create(m)) as log:
        asyncio.run(council.run(Scheduler(log, Pair())))
        log.verify()
        name = m["jobs"][0]["id"]
        lemma = log.result("lemma/" + name)
        item = {"id": log.id, "stage": stage, "assignment": tid, "digest": digest(m)}
        data["runs"] = [item]
        threads.account(data, item, log)
        threads.account(data, item, log)
        director.record_candidate(data, log)
        task = data["tasks"][tid]
        assert task["mathematical_disposition"] == expected
        if vote == "drift":
            assert not lemma and not packets and not data.get("candidate")
            assert log.result("result/" + name)["version"] == 1
            assert not log.result("strength/" + name + "/1/repair")["allow"]
            return
        assert len(packets) == 2 and packets[0] == packets[1]
        if vote == "full":
            assert not lemma and task["evidence_state"] == "candidate"
            assert set(packets[0]) == {"original", "manuscript"}
            assert director.dashboard(data)["full_candidates"] == 1
            assert task["mathematical_disposition"] == "open"
            return
        assert packets[0]["scope_test"] == m["task_contracts"][tid]
        assert packets[0]["manuscript"] == lemma["text"]
        assert task["artifact"] == lemma["sha256"] and task["attempts"] == [log.id]
        assert task["source_claim"] == "c-0" and task["scope"] == p["question"]
        if expected != "open":
            assert len(set(task["reviewer_families"])) == 2 and task["work_state"] == "complete"
        if vote == "missing":
            assert task["work_state"] == "blocked" and task["review_state"] == "pending"
        if vote == "gap":
            assert task["review_state"] == "failed"
        front = director.dashboard(data)
        assert front["resolved"] == int(vote == "RESOLVED") and front["full_candidates"] == 0
        assert front["theorem_status"] == "unresolved"
        if vote == "RESOLVED":
            cid = "ab" * 8
            path = tmp_path / ".melvyn" / "campaigns" / cid / "state.json"
            save(path, data)
            original = path.read_bytes()
            report = rebuild(cid)
            assert path.read_bytes() == original and report.exists()
            assert "resolved_for_scope 1" in report.read_text("utf8")
            # A different blind payload cannot reuse a matching checkpoint or vote.
            from melvyna.scoped import check_lemma

            row = log.call(name + "/lemma/referee_b")
            request = log.get(row["request"])
            request["messages"][-1]["content"] = json.dumps({**packets[1], "manuscript": "changed"})
            log.db.execute(
                "UPDATE calls SET request=?,fingerprint=? WHERE slot=?",
                (
                    log.put(request),
                    digest([log.id, row["slot"], row["role"], request]),
                    row["slot"],
                ),
            )
            log.db.commit()
            check = check_lemma(
                log, m["jobs"][0], log.result("result/" + name), lemma, packets[0]["scope_test"]
            )
            assert check["review_state"] != "passed"
            index = journal_index(log, stage)
            assert len(index["candidates"][lemma["sha256"]]["reviews"]) == 1


def test_strength_and_lossless_packet():
    argument = "a≥k\n" + ("∑ᵢ xᵢ ≤ 1\n" * 1800) + "terminal multiplier bound"
    deps = {"D": {"hypotheses": ["xᵢ ≥ 0"], "equation": "x₁=x₂"}}
    packet = frontier.packet(
        council.ERDOS_200,
        argument,
        frontier.GAP,
        "Check x₁=1",
        source=digest(argument),
        dependencies=deps,
        objections=["Endpoint missing"],
    )
    memory = {"proof_packet": packet, "recent_leads": ["z" * 5000]}
    size = request_bytes({"proof_packet": packet}) + 180
    packed = frontier.pack_memory(memory, lambda v: request_bytes(v) <= size)
    assert frontier.reconstruct(packed["proof_packet"], argument, deps)
    assert not frontier.reconstruct(packet, argument.replace("≤", "<"), deps)
    assert not frontier.reconstruct(packet, argument, {})
    assert packed["omitted_background_sha256"]["recent_leads"] == digest(memory["recent_leads"])
    with pytest.raises(HandoffFull):
        frontier.pack_memory(memory, lambda v: request_bytes(v) <= size - 500)
    assert "a >= k" in frontier.FLOOR["proof"] and frontier.FLOOR["upper_coefficient"] == 1
    assert frontier.compare("STRENGTH: unchanged")["allow"]
    assert not frontier.compare("STRENGTH: unchanged\nL(N) ≤ (2+o(1)) log N")["allow"]
    assert not frontier.compare("STRENGTH: unchanged\n" + r"k\le (2+o(1))\log N")["allow"]
    assert not frontier.compare("STRENGTH: unchanged\nThe case a ≤ k remains open.")["allow"]
    for key, value in (
        ("upper_coefficient", 2),
        ("hypotheses", ["a>k"]),
        ("dependencies", []),
        ("cases", []),
        ("quantifiers", "infinitely many N"),
    ):
        spec = {**frontier.FLOOR, key: value}
        assert not frontier.compare("STRENGTH: " + json.dumps(spec))["allow"]
        spec["explanation"] = "A separate weaker local variant. Retain the original floor."
        assert frontier.compare("STRENGTH: " + json.dumps(spec))["allow"]


def test_exact_arithmetic_against_independent_residue_deletion():
    from examples.erdos200.audit_routes import constants, exact_slice, first_hit

    c = constants()
    assert 0 < c["fixed_coefficient"] < c["interval_supremum"]
    assert c["offset_exponent"] < -0.04 and c["Burgess_power"] < 0
    assert c["margin"] > c["edge_200_over_k_margin"] > 0
    small, large = first_hit(), exact_slice()
    assert len(small["survivors"][43]) == 9 and 554609 not in small["survivors"][43]
    assert large["prime_endpoints"] == 506898 and not large["survivors"]
    x = large["X"]
    low, high = large["inclusive_range"]
    assert [
        (n - math.isqrt(math.isqrt(n**3)) - 1) // x for n in (low - 1, low, high, high + 1)
    ] == [0, 1, 1, 2]

    def is_prime(n):
        return n >= 2 and all(n % d for d in range(2, math.isqrt(n) + 1))

    for result in (small, large):
        lo, hi = result["inclusive_range"]
        q, k = result["Q"], result["k"]
        live = bytearray([1]) * (hi - lo + 1)
        for p in range(2, result["maximum_least_hit"] + 1):
            if not is_prime(p):
                continue
            for j in range(k if p > k else 1):
                offset = (j * q - lo) % p
                live[offset::p] = bytes((hi - lo - offset) // p + 1)
            if k == 15 and p in result["survivors"]:
                assert [lo + i for i, v in enumerate(live) if v] == result["survivors"][p]
            if k == 17 and p == 307:
                assert [lo + i for i, v in enumerate(live) if v] == [12136651, 13646467]
        assert not any(is_prime(lo + i) for i, v in enumerate(live) if v)
    assert is_prime(12136651) and 13646467 % 1471 == 0


def test_bounded_proof_pair(tmp_path, monkeypatch, roster):
    import time

    from melvyna import autonomous, cli
    from melvyna.proof_pair import load_pair
    from melvyna.storage import HOME

    monkeypatch.chdir(tmp_path)
    packet = {"target": council.ERDOS_200, "argument": "Test cancellation"}
    key = digest(packet)
    path = HOME / "prepared" / key / "proof.json"
    save(path, packet)
    args = f"autonomous --erdos-200 --continuous --postdocs 2 --parallel 4 --hours 2 --proof-pair {key}"
    cfg = autonomous.options(cli.parser().parse_args(args.split()))
    data = state()
    data.update(config=cfg, bibliography=load_pair(key), deadline=time.time() + 7200)
    for model in roster.values():
        model.supported_reasoning_efforts = ["low", "high"]
    asyncio.run(director.direct(tmp_path, data, Agents(), roster))
    assert len(data["runs"]) == 1
    assert data["runs"][0]["done"]
    with closing(Journal(data["runs"][0]["id"])) as log:
        assert log.limits["calls"] == 27
        for row in log.rows():
            if not row["role"].startswith("referee"):
                req = log.get(row["request"])
                body = json.loads(req["messages"][-1]["content"])
                assert body["research_memory"]["proof_packet"] == packet
    save(path, dict(packet, argument="changed"))
    with pytest.raises(ProblemError, match="Changed proof packet"):
        load_pair(key)
