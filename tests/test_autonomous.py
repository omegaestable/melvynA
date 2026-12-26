import asyncio
import json

import pytest
from test_core import blocker
from test_workflows import Script

from melvyna import autonomous as auto
from melvyna.cli import dispatch, parser
from melvyna.credentials import ProblemError
from melvyna.storage import Journal


def run(*args):
    asyncio.run(dispatch(parser().parse_args(["autonomous", *args])))


def test_offline(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    run("--erdos-200")
    assert not auto.ROOT.exists()
    for flags in (["--usd", "30"], ["--hours", "nan"], ["--rounds", "0"]):
        with pytest.raises(ProblemError):
            run("--erdos-200", *flags)


def test_campaign(tmp_path, monkeypatch, roster):
    monkeypatch.chdir(tmp_path)
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    plan = auto.council.plan

    def small(*args, **kwargs):
        m = plan(*args, **kwargs)
        m["jobs"] = m["jobs"][:2]
        m.pop("arxiv_query", None)
        return m

    monkeypatch.setattr(auto.council, "plan", small)

    class Local(Script):
        async def generate(self, payload, **kwargs):
            reply = await super().generate(payload, **kwargs)
            return reply.model_copy(
                update={"text": reply.text.replace("STATUS: PROOF", "STATUS: PARTIAL")}
            )

        async def discover(self):
            return roster

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            pass

    monkeypatch.setattr(auto, "Client", Local)
    gap = tmp_path / "gap.json"
    gap.write_text(blocker().model_dump_json())
    from melvyna import execution

    normal = execution.run_log

    async def stop(log, client):
        log.close()
        raise InterruptedError

    monkeypatch.setattr(execution, "run_log", stop)
    with pytest.raises(InterruptedError):
        run("--erdos-200", "--live", "--blocker", str(gap))
    path = next(auto.ROOT.iterdir())

    def read():
        return json.loads((path / "state.json").read_text(encoding="utf8"))

    first = read()["runs"][0]["id"]
    assert "Elsholtz" in str(read()["archive"]["seed"]["literature"])
    monkeypatch.setattr(execution, "run_log", normal)
    run("--resume", path.name, "--live")
    state = read()
    assert state["runs"][0]["id"] == first
    assert [r["stage"] for r in state["runs"]] == ["council", "exchange", "council"]
    assert state["status"] == "No distinct findings"
    log = Journal(state["runs"][-1]["id"])
    assert first in log.manifest["jobs"][0]["focus"]
    log.close()
    run("--resume", path.name, "--live")
    assert read() == state
    archive = auto.collect(auto.ROOT)
    assert len(archive["notes"]) == 2
    assert not archive["skipped"]
    for author, notes in archive["notes"].items():
        assert notes[0]["role"] == "Kimi"
        assert notes[0]["run"] == state["runs"][-1]["id"]
        assert auto.packet(archive, author)["research_memory"]["unverified_excerpts"]
    assert not auto.packet(archive, "unrelated")["research_memory"]["unverified_excerpts"]


def test_continuous_pair_and_cap(tmp_path, monkeypatch, roster):
    from test_collaboration import TASKS, Group

    from melvyna import execution
    from melvyna.providers import PROFESSOR, Receipt

    monkeypatch.chdir(tmp_path)
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    gap = tmp_path / "gap.json"
    gap.write_text(blocker().model_dump_json())
    args = parser().parse_args(
        [
            "autonomous",
            "--erdos-200",
            "--continuous",
            "--hours",
            "6",
            "--blocker",
            str(gap),
            "--allow-openai",
            "--usd",
            "30",
            "--sol-price-ceiling",
            "4",
            "15",
            "--price-ceiling",
            "16",
            "60",
            "--professor-waves",
            "3",
        ]
    )
    cfg = auto.options(args)
    state = {
        "config": cfg,
        "archive": auto.collect(auto.ROOT),
        "runs": [],
        "seen": [],
        "memory": {},
        "status": "running",
        "deadline": auto.time.time() + 21600,
    }

    class Partial(Group):
        async def generate(self, payload, **kwargs):
            reply = await super().generate(payload, **kwargs)
            return reply.model_copy(
                update={"text": reply.text.replace("STATUS: PROOF", "STATUS: PARTIAL")}
            )

    client = Partial(
        [Receipt(status="ok", actual=PROFESSOR, text=json.dumps(TASKS)) for _ in range(3)]
    )

    async def discover():
        pass

    client.discover_sol = discover
    monkeypatch.setattr(auto.council, "literature_search", lambda q: {"leads": [], "status": "ok"})
    orig = execution.run_log

    async def limited(log, client):
        if len(state["runs"]) > 2:
            log.close()
            raise InterruptedError
        if len(state["runs"]) == 1:
            # Two teams of four specialists, two Kimi and two follow-ups each.
            # One author, up to two attacks and rewrites, three pairs of blind reviews.
            assert log.limits["calls"] == 2 * 8 + 11
            assert log.limits["parallel"] == 24
        await orig(log, client)

    monkeypatch.setattr(execution, "run_log", limited)
    with pytest.raises(InterruptedError):
        asyncio.run(auto.drive(tmp_path, state, client, roster))
    assert client.sol >= 2
    observed = set()
    for item in state["runs"][:2]:
        log = Journal(item["id"])
        if item["stage"] == "council":
            assert sum(r["role"] == "postdoc" for r in log.rows()) == 4
            assert sum(r["role"] == "experimentalist" for r in log.rows()) == 2
            assert sum(r["role"] == "author" for r in log.rows()) == 1
            assert not any(r["role"].startswith("referee_") for r in log.rows())
            assert log.call(log.manifest["jobs"][0]["id"] + "/1/repair")
        for row in log.rows():
            req = log.get(row["request"])
            role = row["role"]
            observed.add(role)
            if role in ("referee_a", "referee_b"):
                assert "research_memory" not in str(req)
            elif role in ("analyst", "author", "postdoc", "sol", "professor", "strategy"):
                assert "research_memory" in str(req), role
                assert "0.525" in str(req)
        log.close()
    assert {"analyst", "postdoc", "sol", "professor", "repair"} <= observed
    assert 0 < state["runs"][1]["reserved"] <= 30
    assert state["runs"][2]["stage"] == "council"
    later = auto.remaining_plan(cfg, [{"stage": "exchange", "reserved": 26}])
    assert "--price-ceiling" not in later["flags"]
    assert "4.0" in later["flags"]
    assert auto.remaining_plan(cfg, [{"stage": "exchange", "reserved": 29}]) is None
