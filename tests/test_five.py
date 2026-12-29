"""The real Responses transport and campaign with scripted, offline SSE streams."""

import asyncio
import json
from contextlib import closing

import httpx
import pytest

from melvyna import five
from melvyna import five_protocol as protocol
from melvyna.cli import parser
from melvyna.context import restore_input
from melvyna.credentials import ProblemError
from melvyna.five_protocol import BUDGET, IDS, SOL_HOLD, blind, cost, wave
from melvyna.providers import OA, PROFESSOR, SOL, Client
from melvyna.report import export, local_usage
from melvyna.storage import Journal, digest, write
from melvyna.theory import Theory

ORIGINALS = {p: f"# Original {p}\n\nAll k ≥ 3. Exact question {p}.\n" for p in IDS}
WINDOWS = {PROFESSOR: None, SOL: None}


def sol(index, state="progress", outcome="bound"):
    return {
        "state": state,
        "lead": "P23",
        "reason": f"Check the interval at {index}.",
        "synthesis": f"Combine the independent derivations at {index}.",
        "obstacle": f"Control both tails at {index}.",
        "priorities": {
            p: {
                "outcome": outcome,
                "contribution": f"Claim {p} at {index}",
                "value": f"Controls a tail {p} at {index}",
                "overlap": "The interval differs.",
                "check": "Substitution preserves the inequality.",
                "gap": "No lower bound.",
                "brief": f"Try this polynomial {p} at {index}",
                "test": f"Evaluate the moment {p} at level {index}",
                "acceptance": "A strict upper bound.",
            }
            for p in IDS
        },
        "manuscript": "Anonymous proof text." if state == "root_candidate" else "",
    }


def journal(home):
    return Journal.create(five.manifest(ORIGINALS, "baseline only", WINDOWS), home)


class Streams:
    def __init__(self, states=(), failure=None):
        self.states = list(states)
        self.failure = failure
        self.requests = []
        self.counts = []
        self.gets = self.active = self.peak = self.editors = 0

    def client(self, **_):
        return Client(transport=httpx.MockTransport(self.handle), key_loader=lambda _: "scripted")

    async def handle(self, req):
        assert set(req.extensions["timeout"].values()) == {None}
        if req.method == "GET":
            assert str(req.url) == OA + "/models"
            self.gets += 1
            return httpx.Response(200, json={"data": [{"id": model} for model in WINDOWS]})
        if str(req.url) == OA + "/responses/input_tokens":
            counted = json.loads(req.content)
            self.counts.append(counted)
            assert "max_output_tokens" not in counted and "stream" not in counted
            if self.failure == "count_failed":
                return httpx.Response(503)
            return httpx.Response(
                200,
                json={
                    "object": "response.input_tokens",
                    "input_tokens": 922001 if self.failure == "big" else 640000,
                },
            )
        assert str(req.url) == OA + "/responses"
        body = json.loads(req.content)
        self.requests.append(body)
        model = body["model"]
        assert body["service_tier"] == "default"
        assert body["store"] is False and body["stream"] and "previous_response_id" not in body
        assert body["reasoning"]["effort"] == ("max" if model == PROFESSOR else "xhigh")
        output = []
        if "tools" in body:
            assert body["tool_choice"] == "required"
            assert body["tools"] == [{"type": "web_search"}]
            assert body["max_tool_calls"] == 5 and model == PROFESSOR
            if self.failure != "no_search":
                output.append(
                    {
                        "type": "web_search_call",
                        "status": "completed",
                        "action": {
                            "type": "search",
                            "query": "prime progressions",
                            "sources": [{"url": "https://example.org/lemma"}],
                        },
                    }
                )
            text = "Steering theorem 4 does not apply uniformly."
        elif model == SOL:
            assert body["max_output_tokens"] == 128_000
            assert self.active == 0
            assert body["text"]["format"]["strict"] is True
            self.editors += 1
            state = self.states.pop(0) if self.states else "progress"
            data = sol(self.editors, state)
            if self.failure == "stale":
                data = sol(1)
            text = "not JSON" if self.failure == "malformed" else json.dumps(data)
        else:
            self.active += 1
            self.peak = max(self.active, self.peak)
            await asyncio.sleep(0.005)
            self.active -= 1
            text = "Argument " + body["input"]
            if self.failure in ("big", "large_but_fits", "count_failed"):
                text += "x" * 200_000
            if "P21" in text:
                if self.failure == "timeout":
                    raise httpx.ReadTimeout("offline")
                if self.failure == "http":
                    return httpx.Response(429)
                if self.failure == "wrong":
                    model = "different"
                if self.failure == "interrupted":
                    return httpx.Response(
                        200,
                        headers={"content-type": "text/event-stream"},
                        text='data: {"type":"response.output_text.delta","delta":"fragment"}\n\n',
                    )
        output.append({"type": "message", "content": [{"type": "output_text", "text": text}]})
        result = {
            "id": f"req-{len(self.requests)}",
            "model": model,
            "status": "completed",
            "service_tier": "priority" if self.failure == "premium" else "default",
            "output": output,
            "usage": {"input_tokens": 100, "output_tokens": 800},
        }
        if self.failure == "excess":
            result["usage"]["output_tokens"] = 128001
        event = {"type": "response.completed", "response": result}
        return httpx.Response(
            200,
            headers={"content-type": "text/event-stream"},
            text="data: " + json.dumps(event) + "\n\n",
        )


def run(log, streams):
    async def go():
        async with streams.client() as client:
            await five.conduct(log, client)

    asyncio.run(go())


def test_full_run_exact_questions_atomic_waves_and_replay(tmp_path):
    streams = Streams()
    with closing(journal(tmp_path)) as log:
        run(log, streams)
        assert streams.peak == 5
        assert len(streams.requests) == 30
        assert [r["input"] for r in streams.requests[:5]] == list(ORIGINALS.values())
        assert all("baseline only" not in str(r) for r in streams.requests[:5])
        assert log.result("result/root")["status"] == "budget"
        base = log.path / "report"
        for i in range(5):
            group = streams.requests[6 * i : 6 * i + 6]
            assert [r["model"] for r in group] == [PROFESSOR] * 5 + [SOL]
            packet = restore_input(group[-1]["input"])
            assert len(packet["previous"]) == i
            assert packet["baseline"] == "baseline only"
            for p, req in zip(IDS, group):
                assert packet["questions"][p] == req["input"]
                assert packet["answers"][p] == "Argument " + req["input"]
                assert req["input"].startswith(ORIGINALS[p].rstrip())
                assert (base / f"round-{i + 1:02d}/questions/{p}.md").read_bytes() == req[
                    "input"
                ].encode()
        assert 64_000 <= streams.requests[-2]["max_output_tokens"] < 128_000
        assert all("at 5" in (base / f"current/{p}.md").read_text(encoding="utf8") for p in IDS)
        assert len(json.loads((base / "progress.json").read_bytes())) == 5
        assert "Control both tails at 5" in (base / "index.md").read_text(encoding="utf8")
        assert 0 <= five.Campaign(log, None).remaining() < 22_000_000
        assert sum(r["reserve"] for r in log.rows()) <= 200
        assert local_usage(tmp_path)["attempts"] == 30
        run(log, streams)
        assert len(streams.requests) == 30
        with closing(Theory(log.path, readonly=True)) as graph:
            assert len(graph._records) == 30
            assert {c["status"] for c in graph._records.values()} == {"proposed"}


def test_sol_cannot_start_until_last_astra_finishes(tmp_path):
    streams = Streams(["root_candidate"])
    with closing(journal(tmp_path)) as log:

        async def go():
            release = asyncio.Event()
            entered = asyncio.Event()
            handle = streams.handle

            async def delayed(req):
                body = json.loads(req.content)
                if body["input"] == ORIGINALS["P20"]:
                    entered.set()
                    await release.wait()
                if body["model"] == SOL:
                    assert release.is_set()
                    assert all(log.call(f"round-01/{p}")["status"] == "ok" for p in IDS)
                return await handle(req)

            streams.handle = delayed
            async with streams.client() as client:
                task = asyncio.create_task(five.Campaign(log, client).run())
                # A timeout only on the test harness catches a broken barrier or deadlock.
                async with asyncio.timeout(10):
                    await entered.wait()
                    while sum(r["status"] == "ok" for r in log.rows()) < 4:
                        await asyncio.sleep(0.001)
                    assert log.call("round-01/P20")["status"] == "pending"
                    assert not log.call("round-01/synthesis") and streams.editors == 0
                    release.set()
                    await task

        asyncio.run(go())
        assert streams.editors == 1


def test_megabyte_handoff_uses_exact_count_and_replays_offline(tmp_path):
    streams = Streams(["root_candidate"], failure="large_but_fits")
    with closing(journal(tmp_path)) as log:
        run(log, streams)
        req = streams.requests[-1]
        assert req["model"] == SOL and len(req["input"].encode()) > 1_000_000
        assert len(streams.counts) == 1
        assert streams.counts[0] == {
            k: req[k] for k in ("input", "instructions", "text", "model", "reasoning")
        }
        assert all(
            text == "Argument " + ORIGINALS[p] + "x" * 200_000
            for p, text in restore_input(req["input"])["answers"].items()
        )
        assert log.call("round-01/synthesis")["reserve"] == SOL_HOLD / 1e6
        five.check(log)
        run(log, streams)
        assert len(streams.requests) == 6 and len(streams.counts) == 1


def test_overflow_drops_only_superseded_assessments(tmp_path):
    streams = Streams(failure="big")
    with closing(journal(tmp_path)) as log:

        async def go():
            async with streams.client() as client:
                packet = {
                    "questions": ORIGINALS,
                    "answers": {p: "proof " + p for p in IDS},
                    "previous": ["x" * 950_000, "last assessment"],
                    "baseline": "host note",
                    "first_assessment": sol(1),
                    "steering": "new proof",
                }
                campaign = five.Campaign(log, client)
                req, omitted = await campaign.prepare_editor(packet)
                assert omitted == 1
                assert restore_input(req["input"]) == {
                    **packet,
                    "previous": ["last assessment"],
                    "oldest_assessments_omitted": 1,
                }
                assert (await campaign.prepare_editor(packet)) == (req, omitted)
                assert len(streams.counts) == 1 and not streams.requests

        asyncio.run(go())


def test_preflight_protects_all_five_output_allowances(tmp_path):
    streams = Streams()
    windows = {**WINDOWS, SOL: 5 * 128_000 + 128_000}
    with closing(Journal.create(five.manifest(ORIGINALS, "baseline", windows), tmp_path)) as log:
        with pytest.raises(ProblemError, match="too large"):
            run(log, streams)
        assert not streams.requests and not log.rows()


@pytest.mark.parametrize("state", ["low", "stuck"])
def test_search_and_reroute_then_candidate_is_not_approval(tmp_path, state):
    streams = Streams([state, "progress", "root_candidate"])
    with closing(journal(tmp_path)) as log:
        run(log, streams)
        assert len(streams.requests) == 14
        search, replan = streams.requests[6:8]
        assert restore_input(search["input"])["trigger"] == [state]
        packet = restore_input(replan["input"])
        assert packet["first_assessment"] == sol(1, state)
        assert "theorem 4" in packet["steering"]
        assert packet["search_provenance"][0]["action"]["query"] == "prime progressions"
        assert "at 2" in streams.requests[8]["input"]
        assert log.result("result/root")["status"] == "candidate"
        root = log.path / "report"
        assert (root / "blind/manuscript.md").read_text() == "Anonymous proof text."
        assert (root / "blind/question.md").read_text(encoding="utf8") == protocol.ERDOS_200
        assert sorted(p.name for p in (root / "blind").iterdir()) == [
            "manuscript.md",
            "question.md",
        ]
        assert "example.org" in (root / "round-01/searches.json").read_text()
        assert log.call("round-01/steering")["reserve"] == 22.482


@pytest.mark.parametrize(
    "failure,count",
    [
        ("interrupted", 5),
        ("timeout", 5),
        ("http", 5),
        ("wrong", 5),
        ("excess", 5),
        ("premium", 5),
        ("malformed", 6),
        ("big", 5),
        ("count_failed", 5),
        ("no_search", 7),
    ],
)
def test_no_paid_repair_or_unsafe_handoff(tmp_path, failure, count):
    streams = Streams(["low"], failure=failure)
    with closing(journal(tmp_path)) as log:
        for _ in range(2):
            with pytest.raises(ProblemError):
                run(log, streams)
            assert len(streams.requests) == count
            assert len(log.rows()) == count
            assert not log.result("round-01/next")
            assert log.result("blocker")["reason"]
        if failure == "interrupted":
            assert (log.path / "report/round-01/P21.md").read_text() == "fragment"
        if failure == "big":
            assert (log.path / "report/round-01/P21.md").stat().st_size > 110_000


def test_repeated_test_forces_search_then_stops(tmp_path):
    streams = Streams(failure="stale")
    with closing(journal(tmp_path)) as log:
        run(log, streams)
        assert log.result("result/root")["status"] == "stalled"
        assert log.result("round-02/synthesis")["repeats"] == list(IDS)
        assert len(streams.requests) == 14
        assert not log.result("round-02/next")


def test_unknown_pending_and_altered_reservation_are_quarantined(tmp_path):
    streams = Streams()
    with closing(journal(tmp_path)) as log:
        req = blind(ORIGINALS["P21"])
        log.reserve("round-01/P21", "astra", req, cost(req, WINDOWS) / 1e6)
        with pytest.raises(ProblemError, match="pending"):
            run(log, streams)
        with log.db:
            log.db.execute("UPDATE calls SET reserve=0")
        with pytest.raises(ProblemError, match="Reservation"):
            run(log, streams)
        assert not streams.requests


def test_pause_after_five_then_resume_only_outstanding_calls(tmp_path):
    streams = Streams(["root_candidate"])
    with closing(journal(tmp_path)) as log:

        async def go():
            async with streams.client() as client:
                campaign = five.Campaign(log, client)
                loop = asyncio.get_running_loop()
                loop.call_soon(campaign.pause)
                with pytest.raises(five.Pause):
                    await campaign.run()

        asyncio.run(go())
        assert len(streams.requests) == 5
        run(log, streams)
        assert len(streams.requests) == 6
        assert streams.requests[-1]["model"] == SOL


def args(*flags):
    return parser().parse_args(["erdos-five", *flags])


def test_launcher_binding_and_exclusive_owner(tmp_path, monkeypatch):
    for p in IDS:
        write(tmp_path / "blind" / (p + ".md"), ORIGINALS[p])
    streams = Streams(["root_candidate"])
    monkeypatch.setattr(five, "Client", streams.client)
    asyncio.run(five.launch(args(), tmp_path))
    assert not (tmp_path / "runs").exists() and streams.gets == 0
    asyncio.run(five.launch(args("--discover"), tmp_path))
    assert streams.gets == 1 and not streams.requests
    with five.exclusive(tmp_path / five.KIND), pytest.raises(ProblemError, match="active"):
        asyncio.run(five.launch(args("--live"), tmp_path))
    asyncio.run(five.launch(args("--live"), tmp_path))
    parent = json.loads((tmp_path / five.KIND / "parent.json").read_bytes())
    with pytest.raises(ProblemError, match="Already allocated"):
        asyncio.run(five.launch(args("--live"), tmp_path))
    asyncio.run(five.launch(args("--resume", parent["id"], "--live"), tmp_path))
    assert len(streams.requests) == 6 and streams.gets == 2
    assert len(list((tmp_path / "runs").iterdir())) == 1


def test_reservations_and_no_incomplete_waves():
    smallest = (
        sum(cost(blind(p, protocol.MIN_OUTPUT), WINDOWS) for p in ORIGINALS.values()) + SOL_HOLD
    )
    assert wave(ORIGINALS, smallest - 1, WINDOWS) is None
    assert all(
        r["max_output_tokens"] == protocol.MIN_OUTPUT
        for r in wave(ORIGINALS, smallest, WINDOWS).values()
    )
    with pytest.raises(ProblemError, match="too large"):
        wave(ORIGINALS, BUDGET, {PROFESSOR: 128001})
    with pytest.raises(ProblemError, match="credential"):
        cost(blind("sk-" + "a" * 24), WINDOWS)


def test_reject_shallow_or_ambiguous_decisions():
    value = sol(1, "progress", "blocked")
    assert protocol.assess(value, [], ORIGINALS)["steer_because"] == ["no distinct proposed gain"]
    value["priorities"]["P11"]["test"] = value["priorities"]["P21"]["test"]
    assert protocol.assess(value, [], ORIGINALS)["repeats"] == ["P11"]
    for text in [
        json.dumps(value)[:-1] + ', "lead":"P11"}',
        json.dumps({**value, "manuscript": "accidental manuscript"}),
        json.dumps({**value, "priorities": {**value["priorities"], "P8": {}}}),
        json.dumps({**value, "priorities": {}}),
    ]:
        with pytest.raises(ProblemError):
            protocol.decision(text)


def test_cannot_reroute_a_completed_request(tmp_path):
    streams = Streams(["root_candidate"])
    with closing(journal(tmp_path)) as log:
        run(log, streams)
        row = log.call("round-01/P23")
        assert digest(log.get(row["request"])) == row["request"]
        with pytest.raises(ProblemError, match="changed"):
            log.reserve("round-01/P23", "astra", blind("another problem"))
        assert export(log).is_file()


def test_search_and_five_attempts_survive_a_pause_before_replan(tmp_path):
    streams = Streams(["low", "progress", "root_candidate"])
    with closing(journal(tmp_path)) as log:

        async def go():
            async with streams.client() as client:
                campaign = five.Campaign(log, client)
                send = campaign.call

                async def interrupt(slot, req):
                    reply = await send(slot, req)
                    if slot.endswith("/steering"):
                        campaign.pause()
                    return reply

                campaign.call = interrupt
                with pytest.raises(five.Pause):
                    await campaign.run()

        asyncio.run(go())
        assert len(streams.requests) == 7
        assert (log.path / "report/round-01/provisional/P23.md").is_file()
        assert not (log.path / "report/round-01/next").exists()
        write(log.path / "report/current/P23.md", "Tampered export")
        run(log, streams)
        assert len(streams.requests) == 14
        assert "steering" in restore_input(streams.requests[7]["input"])
        assert "Tampered export" not in json.dumps(streams.requests)
        assert len([r for r in streams.requests if "tools" in r]) == 1


def test_short_sol_window_stops_before_any_attempt(tmp_path):
    streams = Streams()
    m = five.manifest(ORIGINALS, "baseline", {**WINDOWS, SOL: 40001})
    with closing(Journal.create(m, tmp_path)) as log:
        with pytest.raises(ProblemError, match="too large"):
            run(log, streams)
        assert len(streams.requests) == 0


def test_never_skip_unaffordable_redirect(tmp_path):
    streams = Streams(["progress"] * 4 + ["low"])
    with closing(journal(tmp_path)) as log:
        run(log, streams)
        assert len(streams.requests) == 30
        assert not log.call("round-05/steering") and not log.result("round-05/next")
        assert "search" in log.result("result/root")["interruption"]
        assert (log.path / "report/round-05/provisional/P23.md").is_file()


def test_nonrenewable_parent_resumes_with_frozen_inputs(tmp_path, monkeypatch):
    for p in IDS:
        write(tmp_path / "blind" / (p + ".md"), ORIGINALS[p])
    streams = Streams(["root_candidate"])
    monkeypatch.setattr(five, "Client", streams.client)
    with monkeypatch.context() as local:

        async def pause(log, client):
            return None

        local.setattr(five, "conduct", pause)
        asyncio.run(five.launch(args("--live"), tmp_path))
    anchor = json.loads((tmp_path / five.KIND / "parent.json").read_bytes())
    write(tmp_path / "blind/P21.md", "Edited after launch")
    asyncio.run(five.launch(args("--resume", anchor["id"], "--live"), tmp_path))
    assert streams.requests[0]["input"] == ORIGINALS["P21"]
    assert len(streams.requests) == 6
