import asyncio
import json
from contextlib import closing
from math import isqrt

import httpx

from melvyna import native, packets
from melvyna.director import prepare
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal, digest, encode
from melvyna.theory import Theory


def test_exact_fields_and_bounded_deduplication():
    text = "CLAIM: π<4\r\nUSES: x\nHYPOTHESES:\n a ≥ 2\nDERIVATION: α\n β\nFAILURE: none\nGAP: q\nTEST: check"
    card = packets.extract(text, "abc", "panel01/author", "receipt")
    assert len(card["fields"]) == 7
    for field in card["fields"]:
        assert text[field["start"] : field["end"]] == field["value"]
        assert digest(field["value"]) == field["sha256"]
    assert card["fields"][3]["value"] == "α\n β"
    assert list(packets.compact({"a": card, "b": card})) == ["b"]
    assert packets.compact({"b": card}, 10) == {}
    marked = packets.extract("**CLAIM:** α\n## GAP\n**GAP:** open", "run", "panel02/postdoc", "r")
    assert [f["value"] for f in marked["fields"]] == ["α", "open"]
    assert set(packets.balanced({"a": card, "b": marked})) == {"a", "b"}


def test_valuation_counterexample_and_local_densities():
    # The progression starts above k. A multiple of 2 in the step need not lift to 4.
    terms = [5 + 6 * i for i in range(4)]
    assert all(all(n % p for p in range(2, isqrt(n) + 1)) for n in terms)
    assert 6 % 4 != 0
    for m in range(2, 10):
        for p in (2, 3, 5, 7, 11, 13):
            survivors = sum(
                all((a + i * d) % p for i in range(m)) for a in range(p) for d in range(p)
            )
            assert survivors == (p - 1) * max(1, p - m + 1)


def test_runway_and_shared_question(tmp_path, roster):
    cfg = {
        "institution": True,
        "continuous": True,
        "expanded": True,
        "gap": None,
        "students": 1500,
        "panels": 60,
        "parallel": 48,
        "diagnostics": True,
    }
    state = {"config": cfg, "runs": [], "tasks": {}}
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    with closing(Theory(tmp_path)) as graph:
        graph.inherit()
        m, _ = prepare(tmp_path, state, roster, graph)
        a, b = m["jobs"]
        assert a["specialist_roles"] == b["specialist_roles"]
        assert digest(a["research_memory"]) == digest(b["research_memory"]) == m["corpus_sha256"]
        assert "disprove" in b["focus"] and "to prove" in a["focus"]
        assert m["obligation"] == "finite-region"
        assert not packets.admit(m, 1193)
        assert packets.admit(m, 2000)
        with closing(Journal.create(m, tmp_path)) as log:
            s = Scheduler(log, None)
            assert [
                log.deadline - s._stop(k) for k in ("analyst", "postdoc", "author", "referee_a")
            ] == [1710, 1230, 930, 30]
            packets.record(state, log)
            packets.record(state, log)
        with closing(Journal.create(m, tmp_path)) as log:
            packets.record(state, log)
        assert state["obligations"]["finite-region"]["stale"] == 2
        assert prepare(tmp_path, state, roster, graph)[0]["obligation"] == "pointwise-hit"


def test_native_ack_is_not_completion(tmp_path):
    events = [
        {"kind": "tool_call", "name": "ultramath_start", "call_id": "id"},
        {"kind": "tool_result", "call_id": "id", "summary": encode({"members": ["m1"]})},
        {"kind": "model_call", "finish_reason": "stop"},
        {"kind": "assistant", "text": "started"},
        {"kind": "turn_complete"},
    ]
    assert native.summarize(events)["answer"] is None
    assert native.summarize(events[2:])["answer"] == "started"
    routes = []

    def respond(req):
        route = req.url.path.split("/")[-1]
        routes.append(route)
        payload = json.loads(req.content)
        if route == "chat_say":
            assert payload["reasoning_mode"] == "ultramath"
            raise httpx.ReadTimeout("unknown")
        return httpx.Response(
            200,
            json={
                "orgs": {"orgs": [{"name": "Costa Rica", "id": "t"}]},
                "model_catalog": {
                    "models": [{"id": native.MODEL, "reasoning": ["max"]}],
                    "busy_swarm_models": [],
                    "swarm_models": [native.MODEL],
                    "max_subagents": 4,
                },
                "project_create": {
                    "name": "p",
                    "display_name": payload.get("display_name"),
                    "private": True,
                },
                "chat_create": {"session": "s"},
                "chat_stop": {},
                "session_history": {"records": [{"kind": "interrupted"}]},
            }[route],
        )

    result = asyncio.run(
        native.wave(
            [{"question": "q"}],
            transport=httpx.MockTransport(respond),
            key_loader=lambda _: "fake",
            root=tmp_path,
        )
    )
    assert result == ["stop_requested"]
    assert routes.count("chat_say") == 1 and routes[-2:] == ["chat_stop", "session_history"]


def test_joint_solver_reopens_gap_and_reviews_exact_revision(tmp_path, roster):
    from test_swarm import Agents
    from test_workflows import GAP, PASS

    from melvyna import council
    from melvyna.director import record_candidate
    from melvyna.providers import Receipt
    from melvyna.report import export
    from melvyna.solution import eligible

    cfg = {
        "institution": True,
        "continuous": True,
        "expanded": True,
        "gap": None,
        "students": 40,
        "panels": 2,
        "parallel": 4,
    }
    state = {"config": cfg, "runs": [], "tasks": {}}
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    with closing(Theory(tmp_path)) as graph:
        graph.inherit()
        m, _ = prepare(tmp_path, state, roster, graph)
    policy = m["solution"]

    class Repair(Agents):
        async def generate(self, payload, **kwargs):
            system, user = [v["content"] for v in payload["messages"]]
            packet = json.loads(user)
            if system == policy["author"]:
                assert set(packet["notes"]) == {"constructive", "adversarial"}
                text = "STATUS: PARTIAL\nMissing the uniform bound"
            elif system == policy["breakthrough"]:
                assert "target_bridge" in packet["research_memory"]
                text = "fresh argument"
            elif system == policy["repair"]:
                assert packet["unverified_new_argument"] == "fresh argument"
                text = "STATUS: PROOF\n" + ("revised" if packet["objections"] else "first")
            elif "VERDICT:" in system:
                assert set(packet) == {"original", "manuscript"}
                assert packet["original"] == council.ERDOS_200
                text = GAP if packet["manuscript"] == "first" else PASS
            else:
                return await super().generate(payload, **kwargs)
            return Receipt(status="ok", actual=payload["model"], text=text)

    with closing(Journal.create(m, tmp_path)) as log:
        asyncio.run(council.run(Scheduler(log, Repair())))
        log.verify()
        name = m["jobs"][0]["id"]
        result = log.result("result/" + name)
        assert result["version"] == 3 and result["text"] == "revised"
        assert eligible(result, council.ERDOS_200)
        assert not eligible(result, "a weaker target")
        assert not eligible({**result, "text": "edited"}, council.ERDOS_200)
        assert not log.call(name + "/1/referee_a")
        assert len(log.rows()) == m["limits"]["calls"] - 2
        record_candidate(state, log)
        assert state["candidate"]["digest"] == digest("revised")
        assert (export(log).parent / (name + ".md")).read_text() == "revised"
        before = len(log.rows())
        asyncio.run(council.run(Scheduler(log, Repair())))
        assert len(log.rows()) == before


def test_joint_lemma_cannot_close_the_question(tmp_path, roster):
    from test_swarm import Agents
    from test_workflows import PASS

    from melvyna import council
    from melvyna.director import record_candidate
    from melvyna.providers import Receipt
    from melvyna.report import export

    cfg = {
        "institution": True,
        "continuous": True,
        "expanded": True,
        "gap": None,
        "students": 40,
        "panels": 2,
        "parallel": 4,
    }
    state = {"config": cfg, "runs": [], "tasks": {}}
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    with closing(Theory(tmp_path)) as graph:
        graph.inherit()
        m, _ = prepare(tmp_path, state, roster, graph)
    policy = m["solution"]
    packets_seen = []

    class Local(Agents):
        version = 0

        async def generate(self, payload, **kwargs):
            system, user = [v["content"] for v in payload["messages"]]
            if system in (policy["author"], policy["repair"]):
                self.version += 1
                text = (
                    "STATUS: PARTIAL\nBEST: For each integer n, n(n+1) is even.\n"
                    "DERIVATION: One of two consecutive integers is even, so their product is even.\n"
                    "GAP: Divisibility by the other primes is unresolved.\n"
                    f"TEST: Check the valuation for the prime numbered {self.version}."
                )
            elif system == policy["breakthrough"]:
                text = "Test the next larger prime."
            elif "VERDICT:" in system:
                assert "standalone" in system
                packets_seen.append(json.loads(user))
                text = PASS
            else:
                return await super().generate(payload, **kwargs)
            return Receipt(status="ok", actual=payload["model"], text=text)

    with closing(Journal.create(m, tmp_path)) as log, closing(Theory(tmp_path)) as graph:
        for _ in range(2):
            asyncio.run(council.run(Scheduler(log, Local())))
        log.verify()
        name = m["jobs"][0]["id"]
        body, lemma = log.result("result/" + name), log.result("lemma/" + name)
        assert body["status"] == "partial" and not body["closed"] and body["version"] == 3
        assert (
            lemma["standalone_pass"] and not lemma["closed"] and not log.call(name + "/3/referee_a")
        )
        assert packets_seen == [{"original": council.ERDOS_200, "manuscript": lemma["text"]}] * 2
        record_candidate(state, log)
        assert not state.get("candidate")
        graph.ingest(log)
        items = [r for r in graph._records.values() if r["source"].startswith(log.id + "/")]
        verified = [r for r in items if r["status"] == "blind-reviewed"]
        assert len(verified) == 1 and verified[0]["kind"] == "lemma"
        assert "/2/repair#" in verified[0]["source"]
        assert (
            verified[0]["gap"] == lemma["gap"] and verified[0]["derivation"] == lemma["derivation"]
        )
        report = export(log)
        assert "Local lemma only" in report.read_text("utf8")
        assert set(json.loads((report.parent / "summary.json").read_bytes())["jobs"]) == {name}


def test_two_stage_primorial_reduction():
    # For each nonzero step residue, at least two multiples are forced
    # through half the length. Beyond that use the size of the step.
    for m in range(2, 51):
        primes = [p for p in range(2, m + 1) if all(p % q for q in range(2, isqrt(p) + 1))]
        for p in primes:
            for residue in range(p):
                hits = list(range(residue, m + 1, p))
                assert hits
                if 2 * p <= m or residue == 0:
                    assert len(hits) >= 2
                else:
                    # With d>m, even the earliest such term exceeds p.
                    assert 2 + hits[0] * (m + 1) > p
    assert "p<=m/2" in packets.BRIDGE and "d>m" in packets.BRIDGE
