import asyncio

import pytest
from test_workflows import PASS

from melvyna.council import plan, run
from melvyna.providers import ROSTER, Receipt
from melvyna.report import export
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal


@pytest.mark.parametrize("available,recover", [(True, False), (False, False), (False, True)])
def test_rotation(roster, dataset, tmp_path, available, recover, monkeypatch):
    from types import SimpleNamespace

    from melvyna import council

    clock = SimpleNamespace(now=1000)
    monkeypatch.setattr(council, "time", SimpleNamespace(time=lambda: clock.now))
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    m = plan(roster, dataset)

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
        assert len(log.result("matched")) == 30
        assert all(p[ROSTER["glm"]] == p[ROSTER["inkling"]] == "ok" for p in log.result("matched"))
        count = 100 if available or recover else 92
        assert len(log.rows()) == count and client.peak <= 7
        assert (
            sum(r["model"] == ROSTER["kimi"] and r["role"] == "postdoc" for r in log.rows()) == 10
        )
        assert len({r["role"] for r in log.rows()}) == 10
        assert all(
            log.result("result/" + j["id"])["closed"] == (available or (recover and i >= 2))
            for i, j in enumerate(m["jobs"])
        )
        if not available and not recover:
            assert sum(r["model"] == ROSTER["muse"] for r in log.rows()) == 2
        asyncio.run(run(Scheduler(log, client)))
        assert len(log.rows()) == count
        index = export(log)
        assert len(list(index.parent.glob("*-agents.md"))) == 10
        assert "Council overview" in index.read_text("utf8")
    finally:
        log.close()
