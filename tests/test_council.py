import asyncio

import pytest
from test_workflows import PASS

from melvyna.council import plan, run
from melvyna.providers import ROSTER, Receipt
from melvyna.report import export
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal


def test_empty_author_keeps_leads_without_promotion(roster, dataset, tmp_path):
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    manifest = plan(roster, dataset)
    manifest["jobs"] = manifest["jobs"][:2]

    class Partial:
        async def generate(self, payload, **flags):
            system = payload["messages"][0]["content"]
            if "STATUS: PROOF" in system:
                return Receipt(status="incomplete", error="no_visible_answer")
            if "VERDICT:" in system:
                return Receipt(status="ok", text=PASS)
            return Receipt(
                status="incomplete",
                error="truncated",
                text="Useful partial calculation " + ("λ" * 5000),
            )

    log = Journal.create(manifest, tmp_path)
    try:
        asyncio.run(run(Scheduler(log, Partial())))
        result = log.result("result/panel01")
        assert result["status"] == "partial" and not result["closed"]
        assert "Useful partial calculation" in result["text"]
        assert "unfinished" in result["text"] and "excerpt" in result["text"]
        assert len(result["review"]) == 1
    finally:
        log.close()


def test_single_problem_council(roster, dataset):
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    manifest = plan(roster, dataset, hyperfield=True)
    jobs = manifest["jobs"]
    assert len(jobs) == 10 and manifest["limits"]["calls"] == 90
    assert {j["case"] for j in jobs} == {"B3-prob-005"}
    assert len({j["sha256"] for j in jobs}) == 1
    assert len({j["focus"] for j in jobs}) == 5
    assert all(
        left["focus"] == right["focus"] and left["rotation"] % 2 != right["rotation"] % 2
        for left, right in zip(jobs[::2], jobs[1::2])
    )
    assert not manifest["allow_openai"]


@pytest.mark.parametrize(
    "available,recover", [(None, False), (True, False), (False, False), (False, True)]
)
def test_rotation(roster, dataset, tmp_path, available, recover, monkeypatch):
    from types import SimpleNamespace

    from melvyna import council

    clock = SimpleNamespace(now=1000)
    monkeypatch.setattr(council, "time", SimpleNamespace(time=lambda: clock.now))
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    m = plan(roster, dataset)
    if available is not None:
        # Frozen layout of a historical council, with a scripted provider.
        del m["referees_per_panel"]
        m["pool"].append(ROSTER["muse"])
        m["limits"]["calls"] = 100

    class Fake:
        active = peak = 0

        async def generate(self, payload, *, professor=False, postdoc=False):
            assert not professor and postdoc == (payload["model"] == ROSTER["kimi"])
            self.active += 1
            self.peak = max(self.peak, self.active)
            await asyncio.sleep(0)
            self.active -= 1
            if recover and log.result("result/panel01") and log.result("result/panel02"):
                clock.now = 1100
            if payload["model"] == ROSTER["muse"] and not available and clock.now == 1000:
                return Receipt(status="unknown", error="http_503")
            system = payload["messages"][0]["content"]
            text = (
                PASS
                if "VERDICT:" in system
                else "STATUS: PROOF\nExample"
                if "STATUS: PROOF" in system
                else "A lemma"
            )
            return Receipt(status="ok", actual=payload["model"], text=text)

    log = Journal.create(m, tmp_path)
    try:
        client = Fake()
        asyncio.run(run(Scheduler(log, client)))
        assert len(log.result("matched")) == 10
        slots = {r["slot"]: log.get(r["request"]) for r in log.rows()}
        import json

        def packet(slot):
            return json.loads(slots[slot]["messages"][-1]["content"])

        assert slots["panel01/analyst"]["max_tokens"] == 24576
        assert packet("panel01/skeptic")["notes"] == {"analyst": "A lemma", "strategist": "A lemma"}
        assert "skeptic" in packet("panel01/lemma_prover")["notes"]
        assert "prior_panel" in packet("panel05/skeptic")["notes"]
        assert "prior_panel" not in packet("panel03/skeptic")["notes"]
        assert set(packet("panel01/referee_a")) == {"original", "manuscript"}
        assert all(p[ROSTER["glm"]] == p[ROSTER["inkling"]] == "ok" for p in log.result("matched"))
        count = 90 if available is None else 100 if available or recover else 92
        assert len(log.rows()) == count and client.peak <= 7
        assert (
            sum(r["model"] == ROSTER["kimi"] and r["role"] == "postdoc" for r in log.rows()) == 10
        )
        assert len({r["role"] for r in log.rows()}) == (9 if available is None else 10)
        assert all(
            log.result("result/" + j["id"])["closed"] == (available is True or (recover and i >= 2))
            for i, j in enumerate(m["jobs"])
        )
        if available is None:
            assert all(r["model"] != ROSTER["muse"] for r in log.rows())
        elif not available and not recover:
            assert sum(r["model"] == ROSTER["muse"] for r in log.rows()) == 2
        asyncio.run(run(Scheduler(log, client)))
        assert len(log.rows()) == count
        index = export(log)
        assert len(list(index.parent.glob("*-agents.md"))) == 10
        assert "Council overview" in index.read_text("utf8")
    finally:
        log.close()
