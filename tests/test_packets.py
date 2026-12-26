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
        assert prepare(tmp_path, state, roster, graph)[0]["obligation"] == "crt"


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
