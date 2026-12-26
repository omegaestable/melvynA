import asyncio
import json
from types import SimpleNamespace

import httpx
import pytest
from test_workflows import PASS, Script

from melvyna import scheduler, tooling
from melvyna.cli import parser, research_manifest
from melvyna.credentials import ProblemError
from melvyna.providers import ROSTER, Client, Receipt
from melvyna.report import export
from melvyna.scheduler import Scheduler, retry_delay
from melvyna.storage import Journal
from melvyna.workflows import execute, literature_packet


def research(roster, *flags):
    args = parser().parse_args(
        ["run", "research", "--live", "--problem", "examples/squares/problem.md", *flags]
    )
    return research_manifest(args, roster)


def test_roster_and_roles(roster, book):
    assert set(ROSTER) == {"deepseek", "inkling", "kimi", "glm"}
    for author, reviewer in (("deepseek", "inkling"), ("inkling", "deepseek")):
        seats = research(roster, "--author", author)["jobs"][0]["seats"]
        assert seats["author"] == ROSTER[author]
        assert seats["referee_a"] == ROSTER[reviewer]
        assert seats["referee_b"] == ROSTER["glm"]
    with pytest.raises(ProblemError, match="contributed"):
        research(roster, "--author-family", "z-ai")
    with pytest.raises(ProblemError, match="blind review"):
        asyncio.run(Scheduler(book, None).ask("bad", "author", ROSTER["glm"], "", "x"))
    assert not book.rows()
    del roster[ROSTER["glm"]]
    with pytest.raises(ProblemError, match="independent"):
        research(roster)


def test_glm_gateway_does_not_erase_other_review(roster, tmp_path):
    def handle(request):
        payload = json.loads(request.content)
        mid = payload["model"]
        if mid == ROSTER["glm"]:
            return httpx.Response(
                503, json={"error": {"message": "no healthy upstream for this model"}}
            )
        text = PASS if mid == ROSTER["deepseek"] else "STATUS: PROOF\nCandidate"
        return httpx.Response(
            200,
            json={
                "model": mid,
                "choices": [{"message": {"content": text}, "finish_reason": "stop"}],
            },
        )

    log = Journal.create(research(roster, "--quick"), tmp_path)

    async def run():
        async with Client(transport=httpx.MockTransport(handle), key_loader=lambda _: "test") as c:
            await execute(Scheduler(log, c))
            await execute(Scheduler(log, c))

    try:
        asyncio.run(run())
        result = log.result("result/research")
        assert result["status"] == "unreviewed" and not result["closed"]
        assert result["review"][0]["verdict"] == "pass"
        assert "unavailable_upstream" in result["interruption"]
        assert len(log.rows()) == 3
    finally:
        log.close()


def test_bounded_backoff_replays_exactly_once(roster, tmp_path, monkeypatch):
    log = Journal.create(research(roster, "--http-retry-budget", "2"), tmp_path)
    waits = []

    async def sleep(delay):
        waits.append(round(delay))

    monkeypatch.setattr(scheduler.asyncio, "sleep", sleep)
    replies = iter(
        [
            Receipt(status="unknown", error="http_503", http_status=503, retry_after="7"),
            Receipt(status="unknown", error="http_502", http_status=502),
            Receipt(status="ok", text="Recovered"),
        ]
    )

    async def generate(*args, **kwargs):
        return next(replies)

    try:
        for _ in range(2):
            s = Scheduler(log, SimpleNamespace(generate=generate))
            reply = asyncio.run(s.ask("a", "strategy", ROSTER["deepseek"], "", "problem"))
            assert reply.text == "Recovered"
        assert waits == [7, 120]
        assert [row["slot"] for row in log.rows()] == ["a", "a/http-retry-1", "a/http-retry-2"]
        assert len({row["request"] for row in log.rows()}) == 1
        assert retry_delay({"retry_after": "NaN"}) == 60
        assert retry_delay({"retry_after": "Thu, 01 Jan 1970 00:01:15 GMT"}, now=10) == 65
    finally:
        log.close()


@pytest.mark.parametrize(
    "error,code,hint",
    [
        ("transport", None, ""),
        ("http_524", 524, ""),
        ("timeout", None, ""),
        ("quota", 503, ""),
        ("invalid_envelope", None, ""),
        ("http_503", 503, "900"),
    ],
)
def test_uncertain_quota_and_excessive_wait_never_retry(roster, tmp_path, error, code, hint):
    log = Journal.create(research(roster, "--http-retry-budget", "2"), tmp_path)

    async def generate(*args, **kwargs):
        return Receipt(status="unknown", error=error, http_status=code, retry_after=hint)

    try:
        s = Scheduler(log, SimpleNamespace(generate=generate))
        r = asyncio.run(s.ask("a", "strategy", ROSTER["deepseek"], "", "problem"))
        assert r.error == error and len(log.rows()) == 1 and not s.retry_used
    finally:
        log.close()


def test_research_literature_handoff_and_blindness(roster, tmp_path, monkeypatch):
    seen = []

    def search(query, count):
        seen.append((query, count))
        return [{"title": "External lead", "abstract": "Unverified", "status": "unverified_lead"}]

    monkeypatch.setattr(tooling, "arxiv_search", search)
    m = research(
        roster,
        "--source",
        "examples/squares/source.json",
        "--hypothesis",
        "x and y are real",
        "--arxiv-query",
        "ti:pythagorean",
    )
    log = Journal.create(m, tmp_path)
    job = m["jobs"][0]
    source = json.loads(job["sources"][0]["content"])
    citation = {
        "id": "source-1",
        "version": source["version"],
        "locator": "Identity 1",
        "statement": source["statements"]["Identity 1"]["statement"],
    }

    class Reader(Script):
        async def generate(self, payload, **kwargs):
            data = json.loads(payload["messages"][-1]["content"])
            if "unverified_arxiv_leads" in data:
                assert data["unverified_arxiv_leads"][0]["title"] == "External lead"
                return Receipt(
                    status="ok",
                    text=json.dumps({"citations": [citation], "leads": ["Private librarian note"]}),
                )
            return await super().generate(payload, **kwargs)

    try:
        asyncio.run(execute(Scheduler(log, Reader())))
        assert log.result("literature/research")["status"] == "matched"
        assert len(log.rows()) == 11 and m["limits"]["calls"] == 15
        for row in log.rows():
            body = log.get(row["request"])["messages"][-1]["content"]
            if row["role"] in ("strategy", "skeptic", "author", "repair"):
                assert "Private librarian note" in body
            if row["role"].startswith("referee"):
                assert "Private librarian note" not in body and "External lead" not in body
        asyncio.run(literature_packet(Scheduler(log, None), job))
        assert seen == [("ti:pythagorean", 3)]
        assert "research-arxiv.json" in export(log).read_text("utf8")
    finally:
        log.close()


def test_failed_search_and_truncated_author_keep_partial_work(roster, tmp_path, monkeypatch):
    def offline(*args, **kwargs):
        raise httpx.ConnectError("private details")

    class Partial(Script):
        async def generate(self, payload, **kwargs):
            if "STATUS: PROOF" in payload["messages"][0]["content"]:
                return Receipt(status="incomplete", error="truncated", text="Fragment")
            return await super().generate(payload, **kwargs)

    monkeypatch.setattr(tooling, "arxiv_search", offline)
    log = Journal.create(research(roster, "--arxiv-query", "ti:pythagorean"), tmp_path)
    try:
        asyncio.run(execute(Scheduler(log, Partial())))
        assert log.result("arxiv/research")["error"] == "search_failed"
        assert log.result("literature/research")["status"] == "no_sources"
        result = log.result("result/research")
        assert result["status"] == "partial" and not result["closed"]
        assert "Fragment" in result["text"] and "Independent observations" in result["text"]
        assert not result["review"] and log.call("research/1/repair")
        assert "private details" not in json.dumps(log.results())
    finally:
        log.close()


def test_recovery_wait_does_not_hold_dispatch_capacity(roster, tmp_path, monkeypatch):
    manifest = research(roster)
    manifest["limits"]["parallel"] = 1
    log = Journal.create(manifest, tmp_path)
    waiting, release = asyncio.Event(), asyncio.Event()
    order = []

    async def sleep(delay):
        assert 0 < delay <= 60
        waiting.set()
        await release.wait()

    async def generate(req, **kwargs):
        order.append(req["model"])
        if len(order) <= 2:
            return Receipt(status="unknown", error="http_503", http_status=503)
        return Receipt(status="ok", text="Success")

    async def run():
        client = SimpleNamespace(generate=generate)
        s = Scheduler(log, client)
        for slot in ("one", "two"):
            await s.ask(slot, "strategy", ROSTER["deepseek"], "", "question")
        # Restore the outage state from receipts after interruption.
        s = Scheduler(log, client)
        probe = asyncio.create_task(s.ask("probe", "author", ROSTER["deepseek"], "", "question"))
        await asyncio.wait_for(waiting.wait(), timeout=2)
        await asyncio.wait_for(
            s.ask("other", "author", ROSTER["inkling"], "", "question"), timeout=2
        )
        release.set()
        await probe

    try:
        monkeypatch.setattr(scheduler.asyncio, "sleep", sleep)
        asyncio.run(run())
        assert order == [
            ROSTER["deepseek"],
            ROSTER["deepseek"],
            ROSTER["inkling"],
            ROSTER["deepseek"],
        ]
        assert len(log.rows()) == 4
    finally:
        log.close()


def test_large_research_notes_fit_without_cutting_input(roster, tmp_path):
    source = tmp_path / "source.md"
    source.write_text("x" * 21500)
    m = research(roster, "--source", str(source))
    log = Journal.create(m, tmp_path)

    class LongNotes(Script):
        async def generate(self, payload, **kwargs):
            system = payload["messages"][0]["content"]
            if system in (m["solution"]["strategy"], m["solution"]["skeptic"]):
                return Receipt(status="ok", text="Start" + ("λ" * 15000) + "End")
            return await super().generate(payload, **kwargs)

    try:
        asyncio.run(execute(Scheduler(log, LongNotes())))
        draft = log.get(log.call("research/author")["request"])
        packet = json.loads(draft["messages"][-1]["content"])
        assert packet["original"] == m["jobs"][0]["problem"]
        assert packet["sources"] == m["jobs"][0]["sources"]
        assert all(
            "middle omitted" in note and note.endswith("End") for note in packet["proposed_routes"]
        )
        assert all(len(note) > 15000 for note in log.result("routes/research")["routes"])
        assert log.result("result/research")["closed"]
    finally:
        log.close()
