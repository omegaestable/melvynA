import asyncio
import json
from collections import Counter
from contextlib import closing
from fractions import Fraction
from itertools import combinations
from math import isqrt, prod
from pathlib import Path

import pytest
from test_evidence import graph_with, proposal, state
from test_informed import config

from melvyna import council, director, erdos_agenda, packets, tasks, threads
from melvyna.campaign_index import overview
from melvyna.overlap import SharedLanes
from melvyna.providers import Receipt
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal, digest
from melvyna.theory import Theory


def test_fixed_step_crt_expansion_and_remainder():
    primes = (2, 3, 5, 7, 11)
    for k, d in ((3, 6), (3, 30), (4, 42)):
        v = {p: Fraction(1 if d % p == 0 else k, p) for p in primes}
        delta = prod(1 - x for x in v.values())

        def hit(p, n, d=d, k=k):
            return int(any((n + j * d) % p == 0 for j in range(k)))

        starts = range(19, 142)
        true_count = sum(all(not hit(p, n) for p in primes) for n in starts)
        total = 0
        for rank in range(len(primes) + 1):
            for support in combinations(primes, rank):
                modulus = prod(support)

                def g(n, support=support, v=v):
                    return prod((v[p] - hit(p, n)) / (1 - v[p]) for p in support)

                value = sum(map(g, starts))
                total += value
                if rank:
                    period = list(map(g, range(modulus)))
                    assert sum(period) == 0
                    assert (
                        abs(value)
                        <= sum(map(abs, period))
                        == modulus * prod(2 * v[p] for p in support)
                    )
        assert delta * total == true_count


def test_prime_cutoff_includes_square_boundary_and_grouping():
    def prime(n):
        return n >= 2 and all(n % i for i in range(2, isqrt(n) + 1))

    for h, k, d in [(49, 3, 6), (120, 3, 30), (289, 4, 42)]:
        starts = set(range(isqrt(h) + 1, h - (k - 1) * d + 1))
        actual = {n for n in starts if all(prime(n + j * d) for j in range(k))}
        remaining = starts.copy()
        delta = Fraction(1)
        total = Fraction(len(starts), h)
        for p in filter(prime, range(2, isqrt(h) + 1)):
            hit = {n for n in remaining if any((n + j * d) % p == 0 for j in range(k))}
            v = Fraction(1 if d % p == 0 else k, p)
            delta *= 1 - v
            total += (v * len(remaining) - len(hit)) / (h * delta)
            remaining -= hit
        assert remaining == actual and total * h * delta == len(actual)
        if h == 49:
            assert 11 in actual and 37 not in actual  # 37, 43, 49


def test_planning_and_deferred_scope(monkeypatch):
    data = state()
    data["config"] = config()
    assert data["config"]["math_protocol"] == 2
    assert "math_protocol" not in config("--students", "400", "--postdocs", "20")
    items = [{k: v for k, v in proposal(i).items() if k not in tasks.PROPOSAL} for i in range(3)]
    for i, catalog in enumerate((tasks.SECONDARY, tasks.ROUTING_V1, tasks.DEFERRED)):
        monkeypatch.setitem(
            catalog,
            digest([digest(i), items[i]]),
            "Revisit the exception." if i == 2 else {k: proposal(i)[k] for k in tasks.PROPOSAL},
        )
    monkeypatch.setattr(tasks, "CAPACITY", 1)
    tasks.register(data, graph_with(items))
    assert overview(data)["open_task_routing"] == {"active": 1, "backlog": 1, "deferred": 1}
    assert list(data["tasks"].values())[1]["queue"] == "active"
    for i in (0, 1):
        assert Counter(erdos_agenda.CYCLE[i::2]) == {"solve": 3, "challenge": 1, "explore": 1}
    assert len(erdos_agenda.ASSIGN) == 4


def test_whole_notes_omit_by_digest(book):
    packet = {
        "notes": {"a": {"p": "proof", "q": "q" * 200}, "b": {"r": "check"}},
        "manuscript": "fixed",
    }
    got = packets.fit_notes(
        book, "author", packet, "notes", lambda trial: len(json.dumps(trial)) < 140
    )
    assert got["notes"] == {"a": {"p": "proof"}, "b": {"r": "check"}}
    assert book.result("notes/author")["omitted_sha256"] == {"q": digest("q" * 200)}
    assert got["manuscript"] == packet["manuscript"]


def test_relabeling_a_proof_does_not_earn_a_new_review():
    from melvyna.solution import partial_fields

    text = (
        "BEST: bound\nDERIVATION: estimate is x < y.\nDELTA: PROOF first time\n"
        "TASK a: OPEN missing transfer\nGAP: transfer\nTEST: another case"
    )
    previous = [erdos_agenda.proof_key(partial_fields(text))]
    revised = text.replace("first time", "second").replace("another case", "new case")
    assert erdos_agenda.delta({"intent": "partial", "text": revised}, previous) == "repeat"
    assert (
        erdos_agenda.delta({"intent": "partial", "text": revised.replace("<", ">")}, previous)
        == "proof"
    )


@pytest.mark.parametrize("claim", ["REPEAT", "REDUCTION"])
def test_focused_pair_and_paid_evidence(tmp_path, roster, monkeypatch, claim):
    blocker = Path("examples/erdos200/weighted.json").resolve()
    monkeypatch.chdir(tmp_path)
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    data = state()
    data["config"] = config(
        "--postdocs",
        "2",
        "--parallel",
        "4",
        "--allow-openai",
        "--usd",
        "100",
        "--price-ceiling",
        "16",
        "60",
        "--sol-price-ceiling",
        "4",
        "15",
        "--professor-waves",
        "7",
        "--blocker",
        str(blocker),
    )
    with closing(Theory(tmp_path)) as graph:
        graph.inherit()
        graph.followups = lambda *a: (_ for _ in ()).throw(AssertionError("unfiltered gap"))
        plan, stage = director.prepare(tmp_path, data, roster, graph)
    assert stage == "council" and plan["obligation"] == "exact-prime-tail"
    left, right = plan["jobs"]
    assert left["focus"] != right["focus"]
    assert left["research_memory"] == right["research_memory"]
    note = (
        "CLAIM: Provisional observation\nUSES: none\nHYPOTHESES: fixed step\n"
        "DERIVATION: Argument about the period {i}.\nFAILURE: Remaining estimate number {i}.\n"
        "GAP: Can the signed remainder be bounded for method {i}?\nTEST: Check an incomplete period."
    )

    class Local:
        wait_for_completion = True
        count = 0
        drafts = 0

        async def generate(self, payload, **kwargs):
            system = payload["messages"][0]["content"]
            self.count += 1
            text = note.format(i=self.count)
            if "Prove the missing implication from minimal" in system:
                text += "\nDERIVATION: " + "x" * 17000
            if system in (plan["solution"]["author"], plan["solution"]["repair"]):
                self.drafts += 1
                text = (
                    "STATUS: PARTIAL\nBEST: A complete period vanishes.\n"
                    "DERIVATION: Sum the centered factors over independent residues.\n"
                    f"DELTA: {claim} A test of the partial-work declaration.\n"
                    "STRENGTH: unchanged\nTASK exact-prime-tail: OPEN No tail bound.\n"
                    f"GAP: The incomplete sum.\nTEST: Test remainder {self.drafts}."
                )
            return Receipt(status="ok", actual=payload["model"], text=text)

    client = SharedLanes(Local())
    assert client.wait_for_completion
    with closing(Journal.create(plan)) as log:
        asyncio.run(council.run(Scheduler(log, client)))
        item = {"stage": "council", "id": log.id}
        threads.account(data, item, log)
        assert item["math"]["author_claim"] == claim.lower()
        if claim == "REPEAT":
            assert item["skip"] and log.result("omitted/lemma/" + left["id"])
            assert not log.call(left["id"] + "/lemma/referee_a")
        for job in (left, right):
            record = log.result("notes/" + job["id"] + "/postdoc")
            assert len(record["included"]) == 10 and not record["omitted_sha256"]
        author = log.result("notes/" + left["id"] + "/author")
        assert len(author["included"]) == 16
        row = log.call(left["id"] + "/author")
        request = log.get(row["request"])
        assert "x" * 17000 in request["messages"][-1]["content"]
        gap, notes = threads.candidate(log, row["model"])
        evidence = erdos_agenda.obstruction(log, notes)
        assert gap == evidence["question"] and len(evidence["attempts"]) == 2
        assert not erdos_agenda.obstruction(log, {})
        assert erdos_agenda.delta({"intent": "partial", "text": "misformatted"}) == "unclassified"
        log.verify()
    item.update(done=True, reserved=0)
    data["runs"].append(item)
    with closing(Theory(tmp_path)) as graph:
        upcoming, stage = director.prepare(tmp_path, data, roster, graph)
    if claim == "REPEAT":
        assert stage == "council"
    else:
        assert stage == "exchange", item.get("skip")
        assert upcoming["blocker"]["attempts"] == evidence["attempts"]
        assert upcoming["blocker"]["question"] == gap
        assert upcoming["allow_openai"] and upcoming["professor_waves"] == 1 and upcoming["sol"]
