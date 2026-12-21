import asyncio

import pytest
from test_workflows import PASS

from melvyna.council import plan, run
from melvyna.providers import ROSTER, Receipt
from melvyna.report import export
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal


@pytest.mark.parametrize("available", [True, False])
def test_rotation(roster, dataset, tmp_path, available):
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    m = plan(roster, dataset)

    class Fake:
        active = peak = 0

        async def generate(self, payload, *, professor):
            assert not professor and payload["model"] != ROSTER["kimi"]
            self.active += 1
            self.peak = max(self.peak, self.active)
            await asyncio.sleep(0)
            self.active -= 1
            if payload["model"] == ROSTER["muse"] and not available:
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
        assert len(log.rows()) == 100 and client.peak == 8
        assert len({r["role"] for r in log.rows()}) == 10
        assert all(log.result("result/" + j["id"])["closed"] == available for j in m["jobs"])
        if not available:
            assert sum(r["model"] == ROSTER["muse"] for r in log.rows()) == 1
        asyncio.run(run(Scheduler(log, client)))
        assert len(log.rows()) == 100
        index = export(log)
        assert len(list(index.parent.glob("*-agents.md"))) == 10
        assert "Council overview" in index.read_text("utf8")
    finally:
        log.close()
