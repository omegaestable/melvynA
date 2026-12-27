from math import isqrt, log

from test_evidence import graph_with, proposal, state

from melvyna import tasks
from melvyna.campaign_index import overview
from melvyna.storage import digest


def test_routing_is_scoped_to_exact_receipt_proposal_and_new_policy(monkeypatch):
    original = proposal()
    legacy = {k: v for k, v in original.items() if k not in tasks.PROPOSAL}
    annotation = {k: original[k] for k in tasks.PROPOSAL}
    monkeypatch.setitem(tasks.ROUTING_V1, digest([digest(0), legacy]), annotation)
    for enabled, changed, moved in [
        (False, False, False),
        (True, True, False),
        (True, False, True),
        (True, False, False),
    ]:
        data = state()
        if enabled:
            data["config"]["task_routing"] = 1
        source = {**legacy, "expected_evidence": "different"} if changed else legacy
        graph = graph_with([source])
        if moved:
            graph.interventions()[0]["receipt"] = digest(1)
        tasks.register(data, graph)
        tasks.register(data, graph)
        plan = {"jobs": [{"team": "a", "group": "math"}]}
        tasks.assign(data, graph, plan)
        (row,) = data["tasks"].values()
        assert row["task"] == source and row["mathematical_disposition"] == "open"
        assert not row["attempts"] and row["review_state"] == "not_requested"
        if enabled and not changed and not moved:
            assert row["supervisor_routing"] == annotation
            assert plan["task_contracts"][plan["assignment"]]["scope"] == original["question"]
            assert overview(data)["open_task_routing"] == {"active": 1}
        else:
            assert row["triage"] and "assignment" not in plan
            assert overview(data)["open_task_routing"] == {"needs_triage": 1}


def prime(n):
    return n > 1 and all(n % d for d in range(2, isqrt(n) + 1))


def test_forbidden_classes_are_not_the_larger_sieve_denominator():
    m, step, length = 5, 30, 10000
    primes = [p for p in range(2, 126) if prime(p)]
    surviving = [
        a
        for a in range(126, 126 + length)
        if all((a + i * step) % p for p in primes for i in range(m))
    ]
    assert len(surviving) == 24
    sieving = [p for p in primes if p > m]
    h = sum(log(p) for p in sieving)
    assert 0 < (h - log(length)) / (h / m - log(length)) < 9
    assert sum(log(p) / (p - m) for p in sieving) < log(length)


def test_finite_multiplier_witness_and_full_eleven_term_slice():
    assert 516**4 < 4139**3 < 517**4
    assert (4139 - 516 - 1) // (6 * 210) == 2
    assert 4139 - 3 * 210 == 121 * 29
    assert all(prime(4139 - j * 420) for j in range(7))
    # M - M^(3/4) increases for M >= 1. Test the two exact integer boundaries.
    q = 2310
    x = 10 * q
    for threshold, first in [(x, 25094), (2 * x, 49520)]:
        assert (first - 1 - threshold) ** 4 <= (first - 1) ** 3
        assert (first - threshold) ** 4 > first**3
    hits = [
        min(d for j in range(1, 11) for d in range(2, 80) if (endpoint - j * q) % d == 0)
        for endpoint in range(25094, 49520)
        if prime(endpoint)
    ]
    assert len(hits) == 2317 and max(hits) == 79
