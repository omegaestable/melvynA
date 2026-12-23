import asyncio
import json

import httpx
import pytest
from test_core import blocker
from test_workflows import Script

from melvyna.cli import council_handoff, parser, research_manifest
from melvyna.council import plan, run
from melvyna.credentials import ProblemError
from melvyna.providers import PROFESSOR, SOL, Client, Receipt
from melvyna.report import export
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal
from melvyna.workflows import execute


def mixed(tmp_path, roster, *options):
    path = tmp_path / "blocker.json"
    path.write_text(blocker().model_dump_json())
    flags = [
        "run",
        "research",
        "--problem",
        "examples/squares/problem.md",
        "--live",
        "--blocker",
        str(path),
        "--allow-openai",
        "--usd",
        "40",
        *options,
    ]
    return research_manifest(parser().parse_args(flags), roster)


SOL_FLAGS = ["--sol-price-ceiling", "4", "15"]
WAVES = ["--price-ceiling", "10", "50", "--professor-waves", "3"]
TASKS = {
    "summary": "Improve the uniform bound",
    "tasks": [
        {
            "id": "Q1",
            "question": "Can the endpoint be included?",
            "why_decisive": "uniformity",
            "expected_evidence": "an explicit estimate",
        }
    ],
}


class Group(Script):
    def __init__(self, outcomes, *, integrate=True):
        super().__init__()
        self.outcomes = iter(outcomes)
        self.integrate = integrate
        self.kimi = 0
        self.sol = 0

    async def generate(self, payload, *, professor=False, sol=False, postdoc=False):
        mid = payload["model"]
        if professor:
            assert mid == PROFESSOR and payload["reasoning"] == {"effort": "max"}
            assert payload["stream"] and payload["max_output_tokens"] == 128000
            return next(self.outcomes)
        if sol:
            assert mid == SOL and payload["reasoning"] == {"effort": "xhigh"}
            self.sol += 1
            text = f"Sol improvement {self.sol}\nUSES: research/postdoc, invented"
        elif postdoc:
            self.kimi += 1
            text = "BLOCKED\n" + "a" * 3300 + "PIVOTAL DERIVATION" + "b" * 3300
            if self.integrate:
                text += "\nTASK Q1: OPEN the endpoint is uncontrolled"
            text += f"\nGAP: Can one prove the restricted bound for interval {self.kimi}?"
        elif (
            "task_list" in payload["messages"][-1]["content"]
            or "recovery_assignment" in payload["messages"][-1]["content"]
        ):
            if "STATUS: PROOF" in payload["messages"][0]["content"]:
                return await super().generate(payload)
            text = "Fresh student counterexample"
        else:
            return await super().generate(payload)
        return Receipt(status="ok", text=text, actual=mid)


def read(log, slot):
    req = log.get(log.call(slot)["request"])
    return json.loads(req["input"] if "input" in req else req["messages"][-1]["content"])


def test_round_trip_and_worker_recovery(roster, tmp_path):
    m = mixed(tmp_path, roster, *SOL_FLAGS, *WAVES)
    log = Journal.create(m, tmp_path)
    client = Group(
        [
            Receipt(status="incomplete", error="no_visible_answer", actual=PROFESSOR),
            Receipt(status="ok", actual=PROFESSOR, text=json.dumps(TASKS)),
            Receipt(status="unknown", error="http_524", http_status=524, request_id="abc"),
        ]
    )
    try:
        asyncio.run(execute(Scheduler(log, client)))
        assert "PIVOTAL DERIVATION" in str(read(log, "research/sol/develop"))
        assert "Sol improvement 1" in str(read(log, "research/sol/strengthen"))
        assert "Sol improvement 2" in str(read(log, "research/postdoc/sol"))
        assert "Sol improvement 2" in str(read(log, "consult"))
        assert log.result("memory/research/sol/develop")["uses"] == ["research/postdoc"]
        assert "recovery_assignment" in read(log, "research/professor-wave-1/reconstruct")
        prior = read(log, "consult/wave-2")["prior_waves"]
        assert "Fresh student counterexample" in str(prior)
        assert "PIVOTAL DERIVATION" in str(prior)
        assert "interval 3" in prior["question"] and "tasks" not in prior["rounds"][0]
        for slot in (
            "research/sol/wave-2",
            "research/postdoc/wave-2",
            "research/professor-wave-2/reconstruct",
            "research/author",
        ):
            assert read(log, slot)["task_list"] == TASKS
        assert (
            read(log, "consult/wave-3")["prior_waves"]["rounds"][-1]["coverage"]["Q1"]["status"]
            == "OPEN"
        )
        assert not log.call("research/sol/wave-3")
        assert not log.result("integration/3")["advance"]
        assert log.result("integration/3")["next_question"]
        for row in log.rows():
            if row["role"].startswith("referee"):
                assert set(read(log, row["slot"])) == {"original", "manuscript"}
        root = export(log).parent
        meta = json.loads((root / "summary.json").read_bytes())
        assert meta["sol"]["calls"] == 4
        assert meta["incomplete_openai"][-1]["usage"] is None
        assert meta["incomplete_openai"][-1]["request_id"] == "abc"
        recovery = json.loads((root / "recovery-3.json").read_bytes())
        assert recovery["requires_reconciliation"]
        assert "Fresh student counterexample" in str(recovery["findings"])
        assert "research/sol/wave-2" in meta["jobs"]["research"]["feedback_recipients"]["2"]
        assert (root / "memory.json").exists()
        asyncio.run(execute(Scheduler(log, client)))
        assert client.sol == 4
    finally:
        log.close()


@pytest.mark.parametrize("outcome", ["missing_task", "timeout"])
def test_no_blind_retry(roster, tmp_path, outcome):
    answer = (
        Receipt(status="ok", actual=PROFESSOR, text=json.dumps(TASKS))
        if outcome == "missing_task"
        else Receipt(status="unknown", error="timeout", text="fragment")
    )
    log = Journal.create(mixed(tmp_path, roster, *WAVES), tmp_path)
    try:
        asyncio.run(execute(Scheduler(log, Group([answer], integrate=False))))
        assert not log.call("consult/wave-2")
        assert not log.result("integration/1")["advance"]
        assert log.call("research/postdoc/wave-1")
        assert "fragment" not in str(read(log, "research/author"))
        if outcome == "timeout":
            assert (export(log).parent / "consult-fragment.md").read_text() == "fragment"
    finally:
        log.close()


def test_sol_separate_budget(roster, tmp_path):
    with pytest.raises(ProblemError, match="exceed"):
        mixed(tmp_path, roster, *SOL_FLAGS, *WAVES, "--usd", "21")
    m = mixed(tmp_path, roster, *SOL_FLAGS)
    assert m["professor_waves"] == 0
    log = Journal.create(m, tmp_path)
    try:
        asyncio.run(execute(Scheduler(log, Group([]))))
        assert log.call("research/postdoc/sol") and not log.call("consult")
        assert sum(row["reserve"] for row in log.rows()) == pytest.approx(1.456)
    finally:
        log.close()


@pytest.mark.parametrize("done", [True, False])
def test_stream_keeps_visible_fragments_and_usage(done):
    events = [
        {"type": "response.created", "response": {"model": PROFESSOR, "id": "r1"}},
        {"type": "response.output_text.delta", "delta": "visible"},
    ]
    if done:
        events.append(
            {
                "type": "response.completed",
                "response": {
                    "status": "completed",
                    "model": PROFESSOR,
                    "id": "r1",
                    "usage": {"output_tokens": 45000},
                    "output": [
                        {"type": "message", "content": [{"type": "output_text", "text": "visible"}]}
                    ],
                },
            }
        )

    def handler(request):
        return httpx.Response(
            200,
            headers={"content-type": "text/event-stream"},
            content="".join("data: " + json.dumps(e) + "\n\n" for e in events),
        )

    async def send():
        async with Client(
            transport=httpx.MockTransport(handler), key_loader=lambda _: "test"
        ) as client:
            return await client.generate({"model": PROFESSOR, "stream": True}, professor=True)

    receipt = asyncio.run(send())
    assert receipt.text == "visible" and receipt.request_id == "r1"
    assert receipt.status == ("ok" if done else "unknown")
    assert receipt.usage == ({"output_tokens": 45000} if done else None)


def test_council_reassigns_and_preserves_lineage(roster, dataset, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    m = plan(roster, dataset, hyperfield=True, expanded=True)
    m["jobs"] = m["jobs"][:4]

    class Team(Script):
        async def generate(self, payload, *, postdoc=False, **kwargs):
            mid = payload["model"]
            if postdoc:
                text = "A" * 3500 + "KEY STEP" + "B" * 3500
            elif "CLAIM:" in payload["messages"][0]["content"]:
                text = f"CLAIM: same result for {mid}\nGAP: test sharpness\nUSES: analyst"
            else:
                return await super().generate(payload)
            return Receipt(status="ok", text=text, actual=mid)

    log = Journal.create(m)
    try:
        asyncio.run(run(Scheduler(log, Team())))
        assert read(log, "panel01/skeptic")["reassignment"]["test"] == "test sharpness"
        assert log.result("memory/panel01/skeptic")["uses"] == ["panel01/analyst"]
        assert "shared_findings" not in read(log, "panel03/analyst")
        shared = read(log, "panel03/skeptic")["shared_findings"]
        assert "KEY STEP" in shared["panel02/postdoc"]
        assert not any(ref.startswith("panel01/") for ref in shared)
        assert set(read(log, "panel03/referee_b")) == {"original", "manuscript"}
        _, parent = council_handoff(log.id, "inkling")
        assert set(parent["notes"]) == {"panel02/postdoc", "panel03/postdoc"}
        assert "KEY STEP" in parent["notes"]["panel02/postdoc"]["text"]
        gap = tmp_path / "gap.json"
        gap.write_text(blocker().model_dump_json())
        args = parser().parse_args(
            [
                "run",
                "research",
                "--from-council",
                log.id,
                "--blocker",
                str(gap),
                "--live",
                "--allow-openai",
                "--usd",
                "2",
                *SOL_FLAGS,
            ]
        )
        child = Journal.create(research_manifest(args, roster))
        try:
            asyncio.run(execute(Scheduler(child, Group([]))))
            for slot in ("research/strategy", "research/postdoc", "research/sol/develop"):
                assert "KEY STEP" in str(read(child, slot))
            assert "KEY STEP" not in str(read(child, "research/1/referee_b"))
        finally:
            child.close()
    finally:
        log.close()


def test_oversized_derivation_stays_local_and_prevents_escalation(roster, tmp_path):
    class LongProof(Group):
        async def generate(self, payload, **kwargs):
            result = await super().generate(payload, **kwargs)
            if kwargs.get("postdoc"):
                result.text += "\n" + "x" * 33000
            return result

    log = Journal.create(mixed(tmp_path, roster, *SOL_FLAGS, *WAVES), tmp_path)
    try:
        asyncio.run(execute(Scheduler(log, LongProof([]))))
        assert log.result("handoff_error")
        assert len(log.result("memory/research/postdoc")["text"]) > 33000
        assert not log.call("consult") and not log.call("research/sol/develop")
        assert log.call("research/1/referee_a") and log.call("research/1/referee_b")
    finally:
        log.close()


def test_cut_connection_preserves_only_visible_text():
    class Broken(httpx.AsyncByteStream):
        async def __aiter__(self):
            yield b'data: {"type":"response.reasoning.delta","delta":"hidden"}\n\n'
            yield b'data: {"type":"response.output_text.delta","delta":"lemma"}\n\n'
            raise httpx.ReadTimeout("gateway")

    def handler(request):
        return httpx.Response(
            200,
            headers={"content-type": "text/event-stream", "x-request-id": "req"},
            stream=Broken(),
        )

    async def send():
        async with Client(transport=httpx.MockTransport(handler), key_loader=lambda _: "test") as c:
            return await c.generate({"model": PROFESSOR, "stream": True}, professor=True)

    result = asyncio.run(send())
    assert result.text == "lemma" and result.status == "unknown" and result.request_id == "req"
    assert result.usage is None
