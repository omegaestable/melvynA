import asyncio
import json

import httpx
import pytest
from pydantic import ValidationError

from melvyna.credentials import ProblemError
from melvyna.domain import Blocker, Claim, Ledger, qualify
from melvyna.providers import PROFESSOR, ROSTER, Client, Receipt
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal, digest


def test_premise_revision():
    def node(key, *parents):
        return Claim(
            id=key,
            statement=key,
            premises=list(parents),
            scope="lemma",
            review="double_reviewed",
            support="argument",
            evidence=["proof"],
        )

    original = Ledger(
        claims={"a": node("a"), "b": node("b", "a"), "c": node("c", "b"), "d": node("d")}
    )
    modified = original.revise(node("a"))
    assert original.closed("c") and not modified.closed("c")
    assert modified.claims["b"].review == modified.claims["c"].review == "stale"
    assert modified.closed("d")
    with pytest.raises(ValidationError):
        original.revise(node("a", "c"))
    with pytest.raises(ValidationError):
        Ledger(claims={"a": node("a", "unknown")})
    computed = node("a")
    computed.support = "computed"
    assert not Ledger(claims={"a": computed}).closed("a")


def test_reconcile_crash(book):
    req = {"model": "test"}
    book.reserve("a", "author", req)
    second = Journal(book.id, book.path.parents[1])
    try:
        with pytest.raises(ProblemError, match="reconciliation"):
            second.reserve("a", "author", req)
        second.reserve("b", "author", req)
        with pytest.raises(ProblemError, match="concurrency"):
            book.reserve("c", "author", req)
        book.finish("a", Receipt(status="ok", text="done").model_dump())
        assert second.reserve("a", "author", req)["text"] == "done"
        assert second.remaining() == 6
        with pytest.raises(ProblemError, match="packet"):
            second.reserve("a", "author", {"model": "changed"})
        path = book.path / "objects" / book.rows()[0]["receipt"]
        path.write_text("changed")
        with pytest.raises(ProblemError, match="digest"):
            book.verify()
    finally:
        second.close()


def test_concurrent_cap(book):
    book.limits["calls"] = 2

    class Counter:
        n = 0

        async def generate(self, *args, **kwargs):
            self.n += 1
            await asyncio.sleep(0)
            return Receipt(status="ok", text="done")

    client = Counter()

    async def run():
        s = Scheduler(book, client)
        await asyncio.gather(
            *(s.ask(str(i), "strategy", ROSTER["deepseek"], "", "x") for i in range(4)),
            return_exceptions=True,
        )

    asyncio.run(run())
    assert client.n == 2 and book.remaining() == 0


def blocker():
    return Blocker(
        question="Can the remaining uniform bound be proved?",
        definitions="fixed parameters",
        established_inputs="Previous lemma",
        attempts={"geometric": "loses uniformity", "analytic": "constant diverges"},
        countertest="Checked the extremal case",
        independent_diagnosis="Separate reviewer confirmed the gap",
        routine_dependencies=[],
        alternative_ready=False,
        hard_mathematics=True,
    )


def test_professor_gate(book):
    b = blocker()
    m = book.manifest
    m["blocker"] = b.model_dump()
    m.update(
        kind="research", mode="live", allow_openai=True, price_ceiling={"input": 10, "output": 50}
    )
    m["limits"]["usd"] = 6.72
    assert qualify(b, m, 6, 2000) == 6.72
    for change in (
        {"allow_openai": False},
        {"kind": "pilot"},
        {"kind": "audit"},
        {"mode": "scripted"},
        {"price_ceiling": {}},
        {"limits": {**book.limits, "usd": 0}},
    ):
        with pytest.raises(ProblemError):
            qualify(b, {**m, **change}, 6, 2000)
    for change in (
        {"hard_mathematics": False},
        {"attempts": {"one": "failed"}},
        {"alternative_ready": True},
        {"routine_dependencies": ["citation"]},
    ):
        with pytest.raises(ProblemError):
            qualify(b.model_copy(update=change), m, 6, 2000)
    for n, t in [(4, 2000), (6, 5)]:
        with pytest.raises(ProblemError):
            qualify(b, m, n, t)
    calls = []

    def handler(request):
        calls.append(request.url.host)
        payload = json.loads(request.content)
        assert request.headers["Authorization"].split() == ["Bearer", "fake-openai"]
        assert request.url.path == "/v1/responses"
        assert payload["model"] == PROFESSOR and payload["store"] is False
        assert payload["reasoning"] == {"effort": "max"} and "tools" not in payload
        return httpx.Response(
            200,
            json={
                "status": "completed",
                "model": PROFESSOR,
                "output": [
                    {
                        "type": "message",
                        "content": [{"type": "output_text", "text": "untested proposal"}],
                    }
                ],
            },
        )

    async def run():
        async with Client(
            transport=httpx.MockTransport(handler), key_loader=lambda p: "fake-" + p
        ) as c:
            s = Scheduler(book, c)
            with pytest.raises(ProblemError, match="confirmed"):
                await s.consult(b)
            finding = {
                "confirmed": True,
                "packet": digest(b.model_dump()),
                "postdoc": ROSTER["kimi"],
            }
            book.checkpoint("diagnosis", finding)
            assert (await s.consult(b)).text == "untested proposal"
            assert (await s.consult(b)).text == "untested proposal"
            with pytest.raises(ProblemError):
                await s.consult(b.model_copy(update={"question": "Another question completely"}))
            second = Journal.create(m, book.path.parents[1])
            try:
                second.checkpoint("diagnosis", finding)
                with pytest.raises(ProblemError, match="already reserved"):
                    await Scheduler(second, c).consult(b)
                assert not second.rows()
            finally:
                second.close()
            comparison = dict(
                m, professor_mode="feedback", professor_waves=1, feedback_comparison=book.id
            )
            for overrides, error in [
                ({"feedback_comparison": "0" * 16}, "original consultation owner"),
                ({"professor_mode": "research"}, "feedback only"),
                ({}, None),
                ({}, "already reserved"),
            ]:
                arm = Journal.create({**comparison, **overrides}, book.path.parents[1])
                try:
                    arm.checkpoint("diagnosis", finding)
                    if error:
                        with pytest.raises(ProblemError, match=error):
                            await Scheduler(arm, c).consult(b)
                        assert not arm.rows()
                    else:
                        assert (await Scheduler(arm, c).consult(b)).status == "ok"
                finally:
                    arm.close()

    asyncio.run(run())
    assert calls == ["api.openai.com"] * 2
