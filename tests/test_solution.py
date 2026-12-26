"""The general solver must work without campaign metadata or a grading file."""

import asyncio
import json
from contextlib import closing

from test_workflows import Script

from melvyna import cli
from melvyna.solution import eligible
from melvyna.storage import HOME, Journal


def test_solve_preview_live_and_replay(tmp_path, monkeypatch, roster):
    monkeypatch.chdir(tmp_path)
    for worker in roster.values():
        worker.supported_reasoning_efforts = ["high"]
    original = "For all real x, prove x squared is nonnegative."
    question = tmp_path / "question.md"
    question.write_text(original)
    script = Script()

    async def discover(self):
        return roster

    monkeypatch.setattr(cli.Client, "discover", discover)
    monkeypatch.setattr(cli.Client, "generate", script.generate)

    def dispatch(*flags):
        asyncio.run(cli.dispatch(cli.parser().parse_args(flags)))

    dispatch("solve", str(question))
    assert not script.sent and not (HOME / "runs").exists()
    dispatch("solve", str(question), "--live")
    (run,) = (HOME / "runs").iterdir()
    with closing(Journal(run.name)) as log:
        log.verify()
        assert log.limits["calls"] == 13 and log.limits["usd"] == 0
        assert log.manifest["effort"] == "high"
        assert not log.call("research/explain")
        result = log.result("result/research")
        assert eligible(result, original) and result["version"] == 2
        assert len(script.sent) == 9
        attack = log.get(log.call("research/1/attack")["request"])
        packet = json.loads(attack["messages"][-1]["content"])
        assert packet["original"] == original
        assert packet["objections"][0]["finding"] == "Line 2 drops the zero case."
        assert "Full proof candidate" in (log.path / "report/index.md").read_text(encoding="utf8")
    dispatch("resume", run.name, "--live")
    assert len(script.sent) == 9
