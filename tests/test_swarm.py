import asyncio
import json
from collections import Counter
from contextlib import closing

from test_workflows import PASS

from melvyna import council, swarm
from melvyna.providers import ROSTER, Receipt
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal, digest


def plan(roster, index, state, **changes):
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    m = council.plan(roster, erdos=True, expanded=True)
    m.pop("arxiv_query", None)
    cfg = {"students": 1500, "panels": 40, "parallel": 48, "diagnostics": True}
    swarm.configure(m, {**cfg, **changes}, index, state)
    return m


class Agents:
    def __init__(self):
        self.active = self.peak = 0
        self.calls = Counter()

    async def generate(self, payload, **kwargs):
        model = payload["model"]
        self.active += 1
        self.peak = max(self.peak, self.active)
        self.calls[model] += 1
        await asyncio.sleep(0)
        self.active -= 1
        prompt = payload["messages"][0]["content"]
        if "VERDICT:" in prompt:
            text = PASS
        elif "STATUS: PROOF" in prompt:
            text = (
                "STATUS: PARTIAL\nKIND: REDUCTION\nLemma: p > 2 prime implies p is odd by division."
            )
        else:
            text = "CLAIM: p is odd\nUSES: none\nGAP: Need uniformity"
        return Receipt(status="ok", actual=model, text=text)


def test_large_rotation_and_independent_review(tmp_path, roster):
    state = {}
    client = Agents()
    tracks = Counter()
    for index in range(20):
        m = plan(roster, index, state)
        tracks[m["swarm"]["track"]] += 1
        for job in m["jobs"]:
            if not job["isolated"]:
                job["research_memory"] = {"history": "private sentinel"}
        with closing(Journal.create(m, tmp_path)) as log:
            # The throughput fixture does not model power loss. Keep real SQL reservations.
            log.db.execute("PRAGMA synchronous=OFF")
            asyncio.run(council.run(Scheduler(log, client)))
            rows = log.rows()
            assert len(rows) == m["limits"]["calls"] == 85
            assert sum(row["reserve"] for row in rows) == 0
            assert log.remaining() == 0
            swarm.observe(log, state)
            for job in m["jobs"]:
                name = job["id"]
                result = log.result("result/" + name)
                assert result["standalone_pass"] and result["review_scope"] == "reduction"
                assert not result["closed"] and result["status"] == "partial"
                assert set(result["diagnostics"]) == {"applicability", "novelty"}
                assert len({r["family"] for r in result["review"]}) == 2
                assert {r["candidate"] for r in result["review"]} == {digest(result["text"])}
                for role in ("referee_a", "referee_b", "applicability", "novelty"):
                    request = log.get(log.call(name + "/" + role)["request"])
                    system, packet = request["messages"]
                    assert set(json.loads(packet["content"])) == {"original", "manuscript"}
                    assert "private sentinel" not in str(request)
                    assert "Explicit partial results have a GAP" not in system["content"]
                if not index:
                    reconstruct = log.get(log.call(name + "/alternative")["request"])
                    data = json.loads(reconstruct["messages"][-1]["content"])
                    assert set(data["notes"]) == {"analyst", "skeptic"}
            if not index:
                before = client.calls.copy()
                asyncio.run(council.run(Scheduler(log, client)))
                assert client.calls == before
                swarm.observe(log, state)
    assert set(tracks) == set(swarm.TRACKS)
    assert sum(g["visits"] for g in state["groups"].values()) == 20
    assert sum(client.calls.values()) == 1700
    assert client.calls[ROSTER["kimi"]] == 40
    assert client.calls[ROSTER["glm"]] == 80
    assert 32 <= client.peak <= 48


def test_congestion_and_recovery():
    lane = swarm.Window(32, {"width": 16})
    lane.record(1, "ok", False)
    lane.record(4, "ok", False)
    assert lane.width == 8
    lane.record(1, "unknown", True)
    assert lane.width == 4
    for _ in range(4):
        lane.record(1, "ok", False)
    assert lane.width == 6
    busy = swarm.Window(4, {"calls_per_second": 4})
    busy.active = 4
    for t in range(1, 6):
        busy.record(1, "ok", False, t)
    assert busy.throughput == 1
    assert busy.width == 2


def test_review_scopes():
    for kind in ("lemma", "reduction", "counterexample"):
        assert swarm.scope("partial", "KIND: " + kind.upper()) == kind
        for role in ("referee_a", "referee_b"):
            assert "standalone claim" in swarm.review(role, kind)
            assert "complete proof or disproof" in swarm.review(role, "completeness")


def test_reassignment_and_model_backpressure(tmp_path, roster):
    class OneOutage(Agents):
        async def generate(self, payload, **kwargs):
            model = payload["model"]
            if model == failed and "Formalize the quantifiers" in payload["messages"][0]["content"]:
                return Receipt(status="unknown", actual=model, error="http_524", http_status=524)
            return await super().generate(payload, **kwargs)

    cfg = plan(roster, 0, {}, students=40, panels=2, parallel=4)
    failed, healthy = cfg["pool"][:2]
    with closing(Journal.create(cfg, tmp_path)) as log:
        client = OneOutage()
        asyncio.run(council.run(Scheduler(log, client)))
        assert log.call("panel01/analyst")["status"] == "unknown"
        assert log.result("reassignment/panel01/skeptic")["unavailable"] == ["analyst"]
        assert log.result("reassignment/panel02/alternative")["possible_overlap"]
        assert log.result("result/panel02")["standalone_pass"]
        assert log.call("panel02/postdoc")["status"] == "ok"
        assert client.calls[healthy] and client.peak <= 4
        assert len(log.rows()) == cfg["limits"]["calls"]
        projected = {"provider_windows": {failed: {"width": 1, "retry_at": 135, "failures": 2}}}
        m = plan(roster, 1, projected)
        with closing(Journal.create(m, tmp_path)) as later:
            s = Scheduler(later, client)
            assert s.lanes[failed].width == 1 and s.retry_at[failed] == 135
            assert s.lanes[healthy].width > 1 and not s.retry_at[healthy]
