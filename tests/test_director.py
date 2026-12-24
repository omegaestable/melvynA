import asyncio
import json
import time
from contextlib import closing

import pytest
from test_collaboration import TASKS, Group
from test_core import blocker

from melvyna import autonomous, cli, funding
from melvyna.credentials import ProblemError
from melvyna.director import inspect_campaign
from melvyna.providers import PROFESSOR, Receipt
from melvyna.storage import Journal


def config(path, *flags):
    path.write_text(blocker().model_dump_json())
    args = cli.parser().parse_args(
        [
            "autonomous",
            "--erdos-200",
            "--continuous",
            "--hours",
            "6",
            "--students",
            "40",
            "--postdocs",
            "2",
            "--parallel",
            "12",
            "--allow-openai",
            "--blocker",
            str(path),
            "--price-ceiling",
            "16",
            "60",
            "--sol-price-ceiling",
            "4",
            "15",
            "--professor-waves",
            "6",
            "--usd",
            "50",
            *flags,
        ]
    )
    return autonomous.options(args)


def test_funding(tmp_path):
    cfg = config(tmp_path / "gap")
    assert cfg["funding"]["waves"] == 4
    assert funding.plan(cfg, [], eligible=False) is None
    spent = [{"reserved": 1.968, "charges": {"sol": 1.968}}]
    assert "--price-ceiling" in funding.plan(cfg, spent)["flags"]
    for flags in (
        ["--usd", "10"],
        ["--professor-usd", "40", "--sol-usd", "11"],
        ["--sol-usd", "nan"],
        ["--professor-waves", "0"],
    ):
        with pytest.raises(ProblemError):
            config(tmp_path / "gap", *flags)


class Team(Group):
    def __init__(self):
        super().__init__([])
        self.requests = []

    async def discover_paid(self, models):
        return dict.fromkeys(models, 400000)

    async def generate(self, payload, **kwargs):
        if kwargs.get("professor"):
            self.requests.append(json.loads(payload["input"]))
            result = {
                **TASKS,
                "summary": "Audit the polynomial"
                if len(self.requests) == 1
                else "Estimate signed mass",
            }
            return Receipt(status="ok", actual=PROFESSOR, text=json.dumps(result))
        if kwargs.get("postdoc"):
            gap = (
                "Prove the uniform polynomial approximation for small support."
                if not self.requests
                else "Bound signed cancellation for positive intervals at large conductors."
            )
            text = (
                "BLOCKED\nThe r-th moment loses the entire factor when all the frequencies coincide."
                "\nTASK Q1: OPEN The endpoint remains uncontrolled.\nGAP: " + gap
            )
            return Receipt(status="ok", text=text, actual=payload["model"])
        if "BUILD task" in str(payload.get("messages", [{}])[0]):
            return Receipt(
                status="ok",
                actual=payload["model"],
                text="Student strengthens Sol via the identity 2x+2y=2(x+y)."
                if self.requests
                else "Initial polynomial identity",
            )
        r = await super().generate(payload, **kwargs)
        return r.model_copy(update={"text": r.text.replace("STATUS: PROOF", "STATUS: PARTIAL")})


def test_restart_and_two_paid_branches(tmp_path, monkeypatch, roster):
    monkeypatch.chdir(tmp_path)
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    cid = "abcd" * 4
    root = autonomous.ROOT / cid
    root.mkdir(parents=True)
    state = {
        "config": config(tmp_path / "gap"),
        "runs": [],
        "status": "running",
        "deadline": time.time() + 21600,
    }
    original = cli.run_log
    client = Team()

    async def pause(log, provider):
        if len(state["runs"]) == stop:
            log.close()
            raise InterruptedError
        await original(log, provider)

    monkeypatch.setattr(cli, "run_log", pause)
    for stop in (3, 5):
        with pytest.raises(InterruptedError):
            asyncio.run(autonomous.drive(root, state, client, roster))
        state = json.loads((root / "state.json").read_text(encoding="utf8"))
        assert state["tasks"]
    status = inspect_campaign(cid, "professor-status")
    assert status["valid_interventions"] == 2
    assert status["reserved_usd"] == pytest.approx(2 * (9.216 + 3 * 0.984))
    assert len(client.requests) == 2
    assert "Student strengthens Sol" in str(client.requests[1])
    assert "Sol improvement" in str(client.requests[1])
    assert "Audit the polynomial" in str(client.requests[1])
    assert any(t["attempts"] for t in state["tasks"].values())
    assert any(t["parent"] for t in state["threads"].values())
    assert inspect_campaign(cid, "frontier")
    assert inspect_campaign(cid, "theory")["interventions"] == 2
    with closing(Journal(state["runs"][3]["id"])) as log:
        assert log.manifest["parent_claim"]
        # A different journal cannot repurchase this exact consultation.
        with (
            closing(Journal.create(log.manifest)) as copy,
            pytest.raises(ProblemError, match="already reserved"),
        ):
            copy.reserve("consult", "professor", log.get(log.call("consult")["request"]), 9.216)


def test_pending_payment_and_parallel_research(tmp_path, monkeypatch, roster):
    from melvyna import overlap, threads
    from melvyna.director import prepare
    from melvyna.theory import Theory

    monkeypatch.chdir(tmp_path)
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    root = autonomous.ROOT / ("ab" * 8)
    root.mkdir(parents=True)
    cfg = config(tmp_path / "gap")
    state = {"config": cfg, "runs": [], "status": "running", "deadline": time.time() + 21600}
    with closing(Theory(root)) as graph:
        graph.inherit()
        threads.register(state, graph)
        m, _ = prepare(root, state, roster, graph)
        m["limits"]["usd"] = 1
        with closing(Journal.create(m)) as paid:
            from melvyna.providers import SOL

            paid.reserve("research/sol/develop", "sol", {"model": SOL}, 0.984)
            item = {"id": paid.id, "stage": "exchange"}
            state["runs"].append(item)

            async def simulate():
                primary = asyncio.get_running_loop().create_future()
                original = cli.run_log

                async def panel(log, client):
                    assert log.limits["parallel"] == 10
                    assert not log.manifest.get("allow_openai")
                    await original(log, client)
                    primary.set_result(None)

                monkeypatch.setattr(cli, "run_log", panel)
                await overlap.during_exchange(root, state, roster, graph, Team(), primary, poll=0)

            asyncio.run(simulate())
            assert state["runs"][0]["done"]
            assert state["runs"][0]["reserved"] == 0
            item.update(threads.snapshot(state, paid), done=True)
            assert item["uncertain"] == ["research/sol/develop"]
            autonomous.persist(root, state)
            args = cli.parser().parse_args(
                [
                    "reconcile",
                    root.name,
                    "--run",
                    paid.id,
                    "--slot",
                    "research/sol/develop",
                    "--billed-usd",
                    "0.45",
                    "--reference",
                    "invoice-123",
                ]
            )
            asyncio.run(cli.dispatch(args))
            status = inspect_campaign(root.name, "health")
            assert status["known_billed_usd"] == 0.45
            assert status["reserved_usd"] == 0.984
            with pytest.raises(ProblemError, match="needs reconciliation"):
                paid.reserve("research/sol/develop", "sol", {"model": SOL}, 0.984)
