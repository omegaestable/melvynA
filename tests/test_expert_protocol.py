import asyncio
import json
from contextlib import closing
from fractions import Fraction
from itertools import combinations
from math import prod
from pathlib import Path

import pytest
from test_evidence import state
from test_informed import config
from test_workflows import GAP, PASS

from melvyna import council, director, erdos_agenda, funding, supervision, threads
from melvyna.collaboration import HandoffFull
from melvyna.context import pack_paid, request_bytes, restore_input, sectioned_input
from melvyna.credentials import ProblemError
from melvyna.providers import COUNCIL, PROFESSOR, ROSTER, SOL, Receipt
from melvyna.scheduler import Scheduler
from melvyna.solution import partial_fields
from melvyna.storage import Journal, digest, encode
from melvyna.theory import Theory

BLOCKER = Path("examples/erdos200/weighted.json").resolve()
ADVICE = {
    "priority": "exact-prime-tail",
    "test": "Check two adjacent prime ranges.",
    "strongest": "A complete period vanishes.",
    "overlap": "The two averages repeat.",
    "gap": "The exceptional progression is uncontrolled.",
}


def preset():
    return config(
        "--allow-openai",
        "--blocker",
        str(BLOCKER),
        "--price-ceiling",
        "16",
        "60",
        "--sol-price-ceiling",
        "4",
        "15",
        "--professor-first",
        "--until-stopped",
        "--professor-waves",
        "7",
        "--usd",
        "100",
        "--sol-supervision",
    )


def test_partial_notes_preserve_order_and_real_repeats():
    text = "BEST\nA\nDERIVATION\nReal derivation\nDELTA: REFUTATION sign error\nGAP\nB\nTEST\nC"
    for t in (
        text,
        text.replace("\n", "\r\n"),
        "\\documentclass{article}\n\\usepackage{amsmath}\n\\begin{document}\n"
        + text
        + "\n\\end{document}",
    ):
        assert erdos_agenda.delta({"intent": "partial", "text": t}) == "refutation"
        assert not partial_fields(t, flexible=False)
    for t in (
        text + "\nGAP: ambiguous",
        "preamble\n" + text,
        text.replace("GAP\nB", "GAP"),
        text.replace("TEST", "BEST"),
        text.replace("TEST\nC", "TEST"),
        "\\documentclass{article}\n\\usepackage{amsmath}\\def\\X{assumption}\n"
        "\\begin{document}\n" + text + "\n\\end{document}",
    ):
        assert not partial_fields(t)
    assert erdos_agenda.reports_repeat("REPEATS: old-proof")
    assert erdos_agenda.reports_repeat("REPEATS: old-proof with no new contribution.")
    assert not erdos_agenda.reports_repeat(
        "REPEATS: old-proof for the integral. The new part is the sign error."
    )
    assert not erdos_agenda.reports_repeat("REPEATS: none")


def test_lossless_sectioned_utf8_and_strict_budget():
    math = "α\\pi≤β\nSection 3 (4 bytes)\nDONE\r\n" * 1150
    data = {"finding": math, "proof": [math, {"coefficient": "−1"}], "obligation": "x<y"}
    source = {"input": encode(data), "instructions": "Reconstruct.", "model": PROFESSOR}
    packed = pack_paid(source, 96000)
    assert request_bytes(packed) < 96000 < request_bytes(source)
    assert restore_input(packed["input"]) == data
    assert pack_paid(source, request_bytes(source)) == source
    with pytest.raises(HandoffFull):
        restore_input(packed["input"][:-1])
    with pytest.raises(HandoffFull):
        sectioned_input({"$section": 1})


def test_exact_grouping_twist_is_positive_and_coverage_detectable():
    # Include a prime dividing d, a hit density > 1/2 and a sparse hit.
    k, d, primes = 4, 42, (2, 3, 5, 7, 11)
    starts = range(18, 63)
    v = {p: Fraction(1 if d % p == 0 else k, p) for p in primes}
    delta = prod(1 - x for x in v.values())
    hits = {n: {p for p in primes if any((n + j * d) % p == 0 for j in range(k))} for n in starts}
    g = {(p, n): (v[p] - int(p in hits[n])) / (1 - v[p]) for p in primes for n in starts}
    supports = [frozenset(a) for l in range(len(primes) + 1) for a in combinations(primes, l)]
    u = {s: sum(prod(g[p, n] for p in s) for n in starts) for s in supports}
    for a in supports:
        z = {}
        for s in supports:
            z[s - a] = z.get(s - a, 0) + u[s]
        n0 = next((n for n in starts if hits[n].isdisjoint(a)), None)
        if n0 is None:
            assert not any(z.values())
            continue
        b = {p: v[p] / (1 - v[p]) for p in primes}
        t = {p: -min(b[p], 1 / b[p]) if p in hits[n0] else 1 for p in primes}
        tested = sum(x * prod(t[p] for p in s) for s, x in z.items())
        terms = {n: prod(1 + t[p] * g[p, n] for p in primes) for n in starts}
        assert min(terms.values()) >= 0 and sum(terms.values()) == tested
        assert sum(map(abs, z.values())) >= tested >= terms[n0] > 0
        assert terms[n0] * delta == prod(min(1, 1 / b[p]) for p in hits[n0])


def group_data():
    data = state()
    data["config"] = preset()
    for i in range(3):
        m = {
            "kind": COUNCIL,
            "expert_protocol": 1,
            "limits": {"calls": 1, "seconds": 100, "parallel": 1},
            "jobs": [
                {
                    "id": "panel",
                    "problem": council.ERDOS_200,
                    "research_memory": {
                        "obligation": {
                            "id": str(i),
                            "definitions": "d fixed",
                            "acceptance": "Every start",
                        }
                    },
                }
            ],
        }
        with closing(Journal.create(m)) as log:
            model = ROSTER["kimi"]
            log.reserve(
                "panel/postdoc",
                "postdoc",
                {
                    "model": model,
                    "messages": [{"content": encode({"original": council.ERDOS_200})}],
                },
            )
            reply = Receipt(
                status="ok",
                actual=model,
                text=f"CLAIM: Test {i}\nGAP: Every exceptional start\nTEST: Vary d",
            )
            log.finish("panel/postdoc", reply.model_dump())
            log.checkpoint("lemma/panel", {"review": "PRIVATE REVIEW"})
            data["runs"].append(
                {
                    "id": log.id,
                    "digest": digest(m),
                    "stage": "council",
                    "done": True,
                    "reserved": 0,
                    "math": {"author_claim": "reduction", "mode": "solve", "obligation": str(i)},
                }
            )
    return data


@pytest.mark.parametrize("outcome", ["ok", "unknown", "overflow", "wrong_model", "bad_advice"])
def test_supervision_is_advisory_bounded_and_replay_safe(tmp_path, monkeypatch, roster, outcome):
    monkeypatch.chdir(tmp_path)
    data = group_data()
    cfg = data["config"]
    assert funding.supervision_batches(cfg, []) == 2
    if outcome == "overflow":
        data["paid_windows"] = {SOL: 40128}
    m, kind = director.prepare(tmp_path, data, roster, None)
    assert kind == "supervision" and m["limits"]["usd"] == 2.952
    sent = []

    class Client:
        async def generate(self, req, **options):
            assert options == {"sol": True} and req["model"] == SOL
            assert req["reasoning"] == {"effort": "xhigh"} and not req["store"]
            assert "PRIVATE REVIEW" not in req["input"]
            sent.append(req)
            payload = json.loads(req["input"])
            assert ("independent_attempts" in payload) == (len(sent) == 3)
            if outcome == "unknown":
                return Receipt(status="unknown", error="timeout")
            text = f"New derivation {len(sent)}"
            if len(sent) == 3:
                text = encode(
                    {**ADVICE, "priority": "invented"} if outcome == "bad_advice" else ADVICE
                )
            return Receipt(
                status="ok", actual=PROFESSOR if outcome == "wrong_model" else SOL, text=text
            )

    with closing(Journal.create(m)) as log:
        if outcome == "ok":
            asyncio.run(supervision.run(log, Client()))
            asyncio.run(supervision.run(log, Client()))
            assert len(sent) == 3 and sent[0]["input"] == sent[1]["input"]
        else:
            with pytest.raises(ProblemError):
                asyncio.run(supervision.run(log, Client()))
            assert (
                len(sent)
                == {"wrong_model": 1, "unknown": 1, "bad_advice": 3, "overflow": 0}[outcome]
            )
        item = {
            "id": log.id,
            "stage": kind,
            "done": True,
            "councils": m["councils"],
            **threads.snapshot(data, log),
        }
        supervision.record(data, item, log)
        data["runs"].append(item)
        assert item["reserved"] == pytest.approx(0.984 * len(sent))
        assert bool(data.get("sol_advice")) == (outcome == "ok")
        assert not supervision.due(data, roster)
        assert not data["tasks"] and not data.get("candidate")
        assert (log.path / "report" / "index.md").is_file()
        assert director.dashboard(data)["dispatched"] == 0


def test_surplus_never_borrows_from_astra_or_uncertain_work(tmp_path, monkeypatch, roster):
    monkeypatch.chdir(tmp_path)
    data = group_data()
    data["runs"][0]["uncertain"] = ["test"]
    assert not supervision.due(data, roster)
    assert "Uncertain" in data["runs"][-1]["supervision_wait"]
    spent = {"stage": "exchange", "charges": {"sol": 5.904}, "reserved": 5.904}
    assert funding.supervision_batches(data["config"], [spent]) == 0
    assert "--price-ceiling" in funding.plan(data["config"], [spent])["flags"]
    paid = [{"stage": "opening", "reserved": 8.192}]
    batch = {"stage": "supervision", "reserved": 2.952, "charges": {"sol": 2.952}}
    wave = {
        "stage": "exchange",
        "professor_calls": 1,
        "reserved": 12.168,
        "charges": {"sol": 2.952, "professor": 9.216},
    }
    paid.extend([batch, wave])
    assert funding.supervision_batches(data["config"], paid) == 1
    paid.append(batch)
    assert not funding.supervision_batches(data["config"], paid)
    for _ in range(6):
        assert "--price-ceiling" in funding.plan(data["config"], paid)["flags"]
        paid.append(wave)
    assert not funding.plan(data["config"], paid)
    assert sum(r["reserved"] for r in paid) == pytest.approx(99.272)
    with pytest.raises(ProblemError):
        config("--sol-supervision")


def test_concurrent_nominations_and_pending_are_separate():
    data = state()
    data["config"] = preset()
    data["runs"] = [
        {"id": "one", "stage": "council", "done": True, "exchange": "ex"},
        {"id": "two", "stage": "council", "during": "ex", "done": True},
        {
            "id": "ex",
            "stage": "exchange",
            "done": True,
            "qualified": True,
            "skip": "Later rewrite failed",
            "errors": [
                [
                    "context/consult",
                    "preflight overflow",
                    {"request_bytes": 97915, "limit_bytes": 96000},
                ]
            ],
        },
    ]
    assert [r["id"] for r in director.nominees(data)] == ["two"]
    data["paid_unavailable"] = "catalog error"
    assert not list(director.nominees(data))
    assert director.dashboard(data)["nominations"][1]["reason"] == "catalog error"
    del data["paid_unavailable"]
    assert [r["id"] for r in director.nominees(data)] == ["two"]
    view = director.dashboard(data)
    assert len(view["nominations"]) == 2 and view["dispatched"] == 0
    assert "97915" in view["pending_consultations"][0]["reason"]
    data["runs"][2]["professor_calls"] = 1
    assert not director.dashboard(data)["pending_consultations"]
    data["config"]["gap"] = None
    assert not list(director.nominees(data))


@pytest.mark.parametrize("changed", [True, False])
def test_undefined_objects_get_one_repair_and_two_new_blind_reports(
    tmp_path, monkeypatch, roster, changed
):
    monkeypatch.chdir(tmp_path)
    data = state()
    data["config"] = config()
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    with closing(Theory(tmp_path)) as graph:
        graph.inherit()
        m, _ = director.prepare(tmp_path, data, roster, graph)
    packets = []

    class Client:
        drafts = 0

        async def generate(self, req, **kwargs):
            system, user = [v["content"] for v in req["messages"]]
            if "STATUS: PROOF" in system:
                self.drafts += 1
                proof = (
                    "Let X be a Bernoulli bit of mean 1/2. Then E X = 1/2."
                    if self.drafts == 4 and changed
                    else "The desired identity follows from the mean of X."
                )
                text = (
                    f"STATUS: PARTIAL\nBEST\nThe mean is one half.\nDERIVATION: TASK {m['obligation']}: OPEN No bound.\n"
                    f"DELTA: REDUCTION The expectation is computed.\nSTRENGTH: unchanged\n{proof}\nGAP\nNo exclusion.\nTEST\nTry d={self.drafts}."
                )
                if self.drafts == 4:
                    assert "missing definitions" in system
            elif "VERDICT:" in system:
                packets.append(json.loads(user))
                text = (
                    GAP.replace("Line 2 drops the zero case.", "The law of X is undefined.")
                    if len(packets) <= 2
                    else PASS
                )
            else:
                text = "A mathematical suggestion."
            return Receipt(status="ok", actual=req["model"], text=text)

    with closing(Journal.create(m)) as log:
        asyncio.run(council.run(Scheduler(log, Client())))
        log.verify()
        name = m["jobs"][0]["id"]
        if not changed:
            assert len(packets) == 2
            assert log.result("result/" + name)["version"] == 3
            assert "unchanged" in log.result("definition_repair/" + name)["error"]
            assert log.result("initial_lemma/" + name) == log.result("lemma/" + name)
            return
        assert len(log.rows()) == 26 <= log.limits["calls"]
        assert len(packets) == 4 and packets[0] == packets[1] != packets[2] == packets[3]
        assert all(set(p) == {"original", "manuscript"} for p in packets)
        assert log.result("result/" + name)["version"] == 4
        assert not log.result("initial_lemma/" + name)["standalone_pass"]
        assert log.result("lemma/" + name)["standalone_pass"]
        item = {"stage": "council", "id": log.id}
        threads.account(data, item, log)
        assert item["disposition"]["status"] == "OPEN" and "coverage_errors" not in item
        director.record_candidate(data, log)
        assert not data.get("candidate")


def test_director_accounts_for_supervision_once(tmp_path, monkeypatch, roster):
    monkeypatch.chdir(tmp_path)
    data = group_data()
    data.update(seeded=True, bibliography={})
    plan = director.prepare

    def stop_after_batch(path, state, models, graph):
        if state["runs"][-1]["stage"] == "supervision":
            return None, "end"
        return plan(path, state, models, graph)

    class Client:
        async def discover_paid(self, models):
            return dict.fromkeys(models)

        async def generate(self, req, **options):
            assert options == {"sol": True}
            return Receipt(status="ok", actual=SOL, text=encode(ADVICE))

    monkeypatch.setattr(director, "prepare", stop_after_batch)
    asyncio.run(director.direct(tmp_path, data, Client(), roster))
    stage = data["runs"][-1]
    assert stage["done"] and stage["stage"] == "supervision" and stage["contributions"] == 0
    progress = json.loads((tmp_path / "progress.json").read_bytes())
    assert progress["supervision"][0]["advisory"] == ADVICE
    assert progress["reserved_usd"] == pytest.approx(2.952)
    assert not progress["full_candidates"]
    assert not supervision.due(data, roster)
    # Only the named route inherits the test. It cannot alter another route or a reviewer.
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    data["config"]["gap"] = None
    with closing(Theory(tmp_path)) as graph:
        m, _ = plan(tmp_path, data, roster, graph)
        assert m["obligation"] == erdos_agenda.PIVOT[0]
        assert "unverified_sol_test" not in m["jobs"][0]["research_memory"]
        data["runs"].append({"stage": "council", "id": "fourth", "done": True})
        m, _ = plan(tmp_path, data, roster, graph)
        assert m["obligation"] == erdos_agenda.HIGH[0]
        assert m["jobs"][0]["research_memory"]["unverified_sol_test"] == {
            "source": stage["id"],
            "gap": ADVICE["gap"],
            "test": ADVICE["test"],
        }


def test_background_council_reaches_astra_only_after_fresh_kimi(tmp_path, monkeypatch, roster):
    from test_collaboration import TASKS, Group

    from melvyna.report import export
    from melvyna.workflows import execute

    monkeypatch.chdir(tmp_path)
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    data = state()
    data["config"] = preset()
    with closing(Theory(tmp_path)) as graph:
        graph.inherit()
        m, _ = director.prepare(tmp_path, data, roster, graph)
        with closing(Journal.create(m)) as log:
            name = m["jobs"][0]["id"]
            author = council.assignments(m)[name]["author"]
            for role, model, argument, failure in (
                (
                    "postdoc",
                    ROSTER["kimi"],
                    "Use the centered expansion.",
                    "The last incomplete period remains.",
                ),
                (
                    "postdoc_tester",
                    author,
                    "Try a second moment over steps.",
                    "One exceptional step defeats averaging.",
                ),
            ):
                slot = name + "/" + role
                req = {
                    "model": model,
                    "messages": [{"content": encode({"original": council.ERDOS_200})}],
                }
                log.reserve(slot, role, req)
                text = (
                    f"CLAIM: Mathematical observation.\nDERIVATION: {argument}\nFAILURE: {failure}\n"
                    "GAP: Can one control a final interval across two successive prime ranges?\n"
                    "TEST: Check the last remaining progression.\n"
                    "REPEATS: The CRT identity. The new part is the joint deficit test."
                )
                log.finish(slot, Receipt(status="ok", actual=model, text=text).model_dump())
            data["runs"].extend(
                [
                    {
                        "id": log.id,
                        "digest": digest(m),
                        "stage": "council",
                        "during": "prior",
                        "done": True,
                        "reserved": 0,
                    },
                    {"id": "prior", "stage": "exchange", "done": True, "reserved": 0},
                ]
            )
        m, stage = director.prepare(tmp_path, data, roster, graph)
    assert stage == "exchange" and m["council_parent"]["run"] == data["runs"][0]["id"]
    # The same TeX occurs in several mandatory fields. It only fits the paid handoff once.
    m["jobs"][0]["research_memory"]["common_hypotheses"] = ["\\x " * 4400] * 4
    client = Group([Receipt(status="ok", actual=PROFESSOR, text=encode(TASKS))])
    with closing(Journal.create(m)) as log:
        asyncio.run(execute(Scheduler(log, client)))
        log.verify()
        order = [row["slot"] for row in log.rows()]
        assert order.index("research/postdoc") < order.index("research/sol/develop")
        assert (
            order.index("research/sol/strengthen")
            < order.index("research/postdoc/sol")
            < order.index("consult")
        )
        assert log.result("diagnosis/sol")["confirmed"]
        assert log.call("consult")["model"] == PROFESSOR
        assert log.result("packing/consult")["payload_sha256"]
        assert log.result("packing/research/sol/develop")["sectioned"]
        assert log.result("packing/consult")["sectioned"]
        assert threads.snapshot(data, log)["professor_calls"] == 1
        assert export(log).is_file()
