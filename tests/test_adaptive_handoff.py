"""Offline weighted-conductor handoff regression, including exact private replay."""

import asyncio
import json
from contextlib import closing
from pathlib import Path

import httpx
import pytest
from test_collaboration import TASKS, Group, mixed, read

from melvyna.collaboration import INTEGRATE, MEMORY, HandoffFull
from melvyna.context import lemma_packets, request_bytes
from melvyna.credentials import ProblemError
from melvyna.providers import PROFESSOR, ROSTER, SOL, Client, Receipt
from melvyna.roles import DIAGNOSIS, POLICY
from melvyna.scheduler import Scheduler, worker_messages
from melvyna.storage import Journal, digest
from melvyna.workflows import Exchange, execute, professor_task_list


def adaptive(roster, tmp_path):
    m = mixed(tmp_path, roster, "--price-ceiling", "10", "50")
    m["adaptive_context"] = True
    m["limits"]["calls"] += 7
    m["limits"]["input"] = 96000
    return m


def derivation():
    proof = (
        "Assume B >= 1 and M prime.\nLEMMA A: "
        + "x" * 17500
        + "\nLEMMA B: central quantifier for all k "
        + "y" * 17500
        + "\nResidual endpoint condition"
    )
    return {
        **TASKS,
        "feedback": {
            "retained": proof,
            "failed_steps": "The endpoint does not follow from a density estimate.",
            "obstruction": "Uniform control on the positive interval.",
            "next_moves": "Test B=1 independently.",
        },
    }


@pytest.mark.parametrize("split", [False, True])
def test_long_proposal_reaches_students_and_kimi(roster, tmp_path, split):
    m = adaptive(roster, tmp_path)
    if split:
        author = m["jobs"][0]["seats"]["author"]
        # This worker can fit only one part even after the output is clamped.
        m["catalog"][author]["context_window"] = 36000
    brief = derivation()
    answer = Receipt(status="ok", actual=PROFESSOR, text=json.dumps(brief))
    with closing(Journal.create(m, tmp_path)) as log:
        asyncio.run(execute(Scheduler(log, Group([answer]))))
        assert log.result("consultation/wave-1/tasks")["feedback"] == brief["feedback"]
        assert read(log, "research/postdoc/wave-1")["task_list"] == brief
        assert log.result("context/research/postdoc/wave-1")["request_bytes"] > 32000
        for role in ("reconstruct", "skeptic"):
            slot = "research/professor-wave-1/" + role
            if split:
                assert log.result("partition/1")["coverage"] == "lossless"
                assert [
                    read(log, f"{slot}/lemma-{i}")["task_list"] for i in (1, 2)
                ] == lemma_packets(brief)
            else:
                assert read(log, slot)["task_list"] == brief
        assert log.call("research/1/referee_a") and log.call("research/1/referee_b")


def test_no_unmarked_partition_or_discarded_fields():
    brief = derivation()
    brief["feedback"]["retained"] = "a single unmarked derivation"
    with pytest.raises(HandoffFull):
        lemma_packets(brief)
    brief["extra_derivation"] = "a missing endpoint hypothesis"
    raw = json.dumps(brief)
    parsed = professor_task_list("\x60\x60\x60json\n" + raw + "\n\x60\x60\x60")
    assert parsed["original_response"] == raw


@pytest.mark.parametrize(
    "error",
    [
        "invalid_stream",
        "interrupted_stream",
        "http_524",
        "timeout",
        "context_overflow",
        "malformed",
        "transport",
        "no_visible_answer",
    ],
)
def test_partial_or_malformed_advice_goes_to_cheap_recovery(roster, tmp_path, error):
    m = adaptive(roster, tmp_path)
    result = Receipt(
        status="ok" if error == "malformed" else "unknown",
        actual=PROFESSOR,
        error=error,
        text="" if error == "no_visible_answer" else "partial derivation",
    )
    with closing(Journal.create(m, tmp_path)) as log:
        asyncio.run(execute(Scheduler(log, Group([result]))))
        packet = read(log, "research/professor-wave-1/reconstruct")
        assert "recovery_assignment" in packet
        if result.text:
            assert packet["unverified_fragment"] == result.text
        assert log.result("integration/1")["advance"] is False
        assert log.call("research/postdoc/wave-1")
        assert sum(r["role"] == "professor" for r in log.rows()) == 1


def test_exact_private_handoff(tmp_path):
    rid = "58d59549596148f9"
    if not (Path(".melvyn/runs") / rid / "run.db").exists():
        pytest.skip("Private campaign absent. Public long-response fixtures run separately.")
    with closing(Journal(rid)) as old:
        old.verify()
        assert "exceeds the input allowance" in old.result("handoff_error")["error"]
        manifest = old.manifest
        brief = professor_task_list(old.get(old.call("consult")["receipt"])["text"])
        slots = [
            "research/professor-wave-1/reconstruct",
            "research/professor-wave-1/skeptic",
            "research/sol/wave-1",
        ]
        notes = {slot: old.result("memory/" + slot) for slot in slots}
        for slot, note in notes.items():
            assert digest(note["text"]) == note["sha256"]
            assert old.get(old.call(slot)["receipt"])["text"] == note["text"]
    # All writes, including board checkpoints and simulated calls, go into the temporary home.
    system = f"{POLICY}\n{DIAGNOSIS}\n{MEMORY}\n{INTEGRATE}"
    with closing(Journal.create(manifest, tmp_path)) as log:
        exchange = Exchange(Scheduler(log, Group([])), manifest["jobs"][0])
        exchange.board.notes = dict(notes)
        base = {**exchange.base, "task_list": brief}
        with pytest.raises(HandoffFull, match="Complete required"):
            exchange.worker_packet(system, base, required=slots, model=exchange.kimi)
    with closing(Journal.create({**manifest, "adaptive_context": True}, tmp_path)) as log:
        exchange = Exchange(Scheduler(log, Group([])), manifest["jobs"][0])
        exchange.board.notes = dict(notes)
        asyncio.run(exchange.assess(base, "/wave-1", slots))
        slot = "research/postdoc/wave-1"
        packet = read(log, slot)
        assert packet["task_list"] == brief
        assert packet["attempts"] == [n["text"] for n in notes.values()]
        size = request_bytes(worker_messages(system, packet)) + 128
        assert size > 32000
        print(
            "Legacy bound used", size, "wire bytes", log.result("context/" + slot)["request_bytes"]
        )


def test_paid_capability_discovery_and_exact_wire_size():
    payload = {"model": ROSTER["inkling"], "messages": [{"content": "a\\b\nλ"}]}

    def respond(request):
        if request.method == "GET":
            return httpx.Response(
                200, json={"data": [{"id": PROFESSOR, "context_window": 240000}, {"id": SOL}]}
            )
        assert len(request.content) == request_bytes(payload)
        return httpx.Response(400, json={"error": {"code": "context_length_exceeded"}})

    async def check():
        async with Client(
            transport=httpx.MockTransport(respond), key_loader=lambda _: "fake"
        ) as client:
            assert await client.discover_paid([SOL, PROFESSOR]) == {SOL: None, PROFESSOR: 240000}
            with pytest.raises(ProblemError):
                await client.discover_paid(["unapproved"])
            assert (await client.generate(payload)).error == "context_overflow"

    asyncio.run(check())


def test_cancellation_keeps_visible_fragment_and_blocks_replay(tmp_path, roster):
    class Paused(httpx.AsyncByteStream):
        async def __aiter__(self):
            yield b'data: {"type":"response.created","response":{"id":"r1","model":"gpt-6.3-astra"}}\n\n'
            yield b'data: {"type":"response.output_text.delta","delta":"visible result"}\n\n'
            ready.set()
            await asyncio.Event().wait()

    ready = asyncio.Event()
    sends = []

    def respond(request):
        sends.append(request.url)
        return httpx.Response(200, headers={"content-type": "text/event-stream"}, stream=Paused())

    async def run(log):
        async with Client(
            transport=httpx.MockTransport(respond), key_loader=lambda _: "fake"
        ) as client:
            s = Scheduler(log, client)
            req = {"model": PROFESSOR, "stream": True}
            task = asyncio.create_task(s._dispatch("consult", "professor", req, cost=1))
            await asyncio.wait_for(ready.wait(), timeout=2)
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
            replay = await s._dispatch("consult", "professor", req, cost=1)
            assert replay.status == "unknown" and replay.text == "visible result"
            assert replay.request_id == "r1" and len(sends) == 1

    with closing(Journal.create(adaptive(roster, tmp_path), tmp_path)) as log:
        asyncio.run(run(log))


def test_adaptive_scoped_reviews_and_student_kimi_sol_order(tmp_path, roster):
    class Partial(Group):
        async def generate(self, payload, **kwargs):
            if "STATUS: PROOF" in payload.get("messages", [{"content": ""}])[0]["content"]:
                return Receipt(
                    status="ok",
                    text="STATUS: PARTIAL\nKIND: reduction\nRestricted interval theorem.",
                    actual=payload["model"],
                )
            return await super().generate(payload, **kwargs)

    m = mixed(tmp_path, roster, "--price-ceiling", "10", "50", "--sol-price-ceiling", "4", "15")
    m["adaptive_context"] = True
    m["limits"]["calls"] += 7
    answer = Receipt(status="ok", actual=PROFESSOR, text=json.dumps(TASKS))
    with closing(Journal.create(m, tmp_path)) as log:
        asyncio.run(execute(Scheduler(log, Partial([answer]))))
        assess = read(log, "research/postdoc/students-1")
        assert "Fresh student counterexample" in assess["attempts"]
        assert "research/postdoc/students-1" in read(log, "research/sol/wave-1")["findings"]
        assert "Sol improvement 3" in str(read(log, "research/postdoc/wave-1")["attempts"])
        result = log.result("result/research")
        assert result["standalone_pass"] and result["independent_pair"] and not result["closed"]
        assert result["review_scope"] == "reduction"
        a, b = [read(log, "research/1/referee_" + r) for r in "ab"]
        assert a == b and set(a) == {"original", "manuscript"}


def test_focus_preserves_cited_premises_and_the_original_memory():
    from melvyna.context import focused_memory

    memory = {
        "theory": {
            "claims": {
                "p1": {"statement": "for every k"},
                "p2": {"dependencies": ["p1"]},
                "p3": {"statement": "unrelated" * 300},
            }
        },
        "previous_professor": derivation(),
    }
    before = digest(memory)
    smaller = focused_memory(memory, ["USES: p2"])
    assert digest(memory) == before
    assert smaller["previous_professor"] == memory["previous_professor"]
    assert smaller["theory"]["claims"] == {k: memory["theory"]["claims"][k] for k in ("p1", "p2")}
    assert smaller["theory"]["full_theory_digest"] == digest(memory["theory"])


def test_damaged_paid_envelope_recovers_only_visible_attributed_text():
    def respond(request):
        return httpx.Response(
            200,
            json={
                "model": PROFESSOR,
                "id": "r123",
                "status": "completed",
                "output": [
                    {"type": "reasoning", "content": [{"type": "output_text", "text": "private"}]},
                    {
                        "type": "message",
                        "content": [{"type": "output_text", "text": "reusable"}, {}],
                    },
                ],
            },
        )

    async def send():
        async with Client(transport=httpx.MockTransport(respond), key_loader=lambda _: "fake") as c:
            return await c.generate({"model": PROFESSOR}, professor=True)

    result = asyncio.run(send())
    assert result.status == "unknown" and result.error == "invalid_envelope"
    assert result.request_id == "r123" and result.text == "reusable"
