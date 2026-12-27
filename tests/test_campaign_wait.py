import asyncio
import json
import time

import httpx
import pytest

from melvyna import autonomous, cli
from melvyna.credentials import ProblemError
from melvyna.providers import ROSTER, Client
from melvyna.scheduler import Scheduler


def test_legacy_resume_wait_policy_persists_without_moving_deadline(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cid = "abcd" * 4
    root = autonomous.ROOT / cid
    root.mkdir(parents=True)
    deadline = time.time() + 3600
    state = {
        "status": "running",
        "config": {"flags": [], "continuous": True},
        "deadline": deadline,
        "runs": [],
    }
    autonomous.persist(root, state)
    observed = []

    async def discover(self):
        return {}

    async def drive(path, state, client, models):
        assert state["deadline"] == deadline
        observed.append(client.wait_for_completion)

    monkeypatch.setattr(Client, "discover", discover)
    monkeypatch.setattr(autonomous, "drive", drive)
    for flags in (
        ["resume", cid],
        ["autonomous", "--resume", cid, "--no-request-timeout"],
        ["resume", cid],
    ):
        asyncio.run(cli.dispatch(cli.parser().parse_args([*flags, "--live"])))
    assert observed == [False, True, True]
    saved = json.loads((root / "state.json").read_text(encoding="utf8"))
    assert saved["wait_for_completion_since"] <= time.time()
    assert saved["deadline"] == deadline and saved["runs"] == []


def test_continuous_defaults_and_explicit_limit():
    def options(*flags):
        args = cli.parser().parse_args(["autonomous", "--erdos-200", *flags])
        return autonomous.options(args)

    assert options("--continuous", "--hours", "6")["wait_for_completion"]
    assert options("--continuous", "--until-stopped")["wait_for_completion"]
    assert not options("--continuous", "--until-stopped", "--request-seconds", "60")[
        "wait_for_completion"
    ]
    assert not options()["wait_for_completion"]
    with pytest.raises(ProblemError, match="continuous"):
        options("--no-request-timeout")


def test_wait_across_deadline_but_refuse_new_calls(book):
    calls = []
    model = ROSTER["deepseek"]

    async def respond(request):
        calls.append(request.extensions["timeout"])
        await asyncio.sleep(0.08)
        return httpx.Response(
            200,
            json={
                "model": model,
                "choices": [{"message": {"content": "finished"}, "finish_reason": "stop"}],
            },
        )

    async def run():
        async with Client(
            transport=httpx.MockTransport(respond),
            key_loader=lambda _: "test",
            wait_for_completion=True,
        ) as client:
            scheduler = Scheduler(book, client)
            book.deadline = time.time() + 0.04
            reply = await scheduler.ask("first", "referee_a", model, "", "question")
            assert reply.status == "ok" and reply.text == "finished"
            assert time.time() > book.deadline
            with pytest.raises(ProblemError, match="Time reserve"):
                await scheduler.ask("late", "referee_b", model, "", "question")
            assert len(calls) == 1 and all(value is None for value in calls[0].values())
            assert book.call("late") is None

    asyncio.run(run())
