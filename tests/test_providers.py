import asyncio
import subprocess

import httpx
import pytest

from melvyna.credentials import ProblemError, load_key, location, parse_key, redact
from melvyna.providers import PROFESSOR, ROSTER, Client, unpack
from melvyna.scheduler import Scheduler
from melvyna.storage import safe_input

KEY = "nuc_ak_" + "canary" * 5
OTHER = "sk-" + "private" * 6


def test_professor_read_timeout_is_separate():
    seen = []

    def handler(request):
        seen.append(request.extensions["timeout"]["read"])
        return httpx.Response(503)

    async def run():
        async with Client(transport=httpx.MockTransport(handler), key_loader=lambda _: "test") as c:
            await c.generate({"model": PROFESSOR}, professor=True)
            await c.generate({"model": ROSTER["deepseek"]})

    asyncio.run(run())
    assert seen == [None, 360]


@pytest.mark.parametrize("name,key,mark", [("openmathos", KEY, "---"), ("openai", OTHER, "...")])
def test_credentials(name, key, mark):
    assert parse_key(name, key + "\n") == key
    assert parse_key(name, f"heading\n{mark}\n\n{key}") == key
    for bad in [
        "",
        "nuc_oc_" + "p" * 20,
        KEY + "\n" + OTHER,
        f"{mark}\n{mark}\n{key}",
        KEY + "\n" + mark + "\n" + key,
        KEY if name == "openai" else OTHER,
    ]:
        with pytest.raises(ProblemError) as error:
            parse_key(name, bad)
        assert key not in str(error.value)
    assert key not in redact("Bearer " + key)
    with pytest.raises(ProblemError):
        safe_input({"message": key})


def test_secret_path(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENMATHOS_API_KEY", raising=False)

    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    git("init")
    assert location("openmathos", tmp_path) == "absent"
    folder = tmp_path / ".secrets"
    folder.mkdir()
    (folder / "openmathos.txt").write_text(KEY)
    with pytest.raises(ProblemError):
        load_key("openmathos", tmp_path)
    (tmp_path / ".gitignore").write_text("/.secrets/\n")
    assert load_key("openmathos", tmp_path) == KEY
    git("add", "--force", ".secrets/openmathos.txt")
    with pytest.raises(ProblemError):
        load_key("openmathos", tmp_path)
    monkeypatch.setenv("OPENMATHOS_API_KEY", KEY)
    assert load_key("openmathos", tmp_path) == KEY


def test_catalog_pagination_and_switches(roster):
    rows = [m.model_dump() for m in roster.values()]
    rows[0]["supported_reasoning_efforts"] = ["off", "on"]
    rows[1]["supported_reasoning_efforts"] = ["low", "max"]

    def handler(request):
        assert request.url.host == "os.openmathmodel.org"
        assert request.headers["authorization"] == "Bearer " + KEY
        assert "anthropic-version" not in request.headers
        if not request.url.query:
            return httpx.Response(
                200,
                json={
                    "data": [rows[0], {"id": "claude-openmathos-test"}],
                    "last_id": "next",
                    "has_more": True,
                },
            )
        assert request.url.params["after_id"] == "next"
        return httpx.Response(200, json={"data": rows[1:], "has_more": False})

    async def run():
        async with Client(transport=httpx.MockTransport(handler), key_loader=lambda _: KEY) as c:
            return await c.discover()

    models = list(asyncio.run(run()).values())
    assert len(models) == 4
    assert models[0].options("off") == {"reasoning": {"enabled": False}}
    assert models[1].options("max") == {"reasoning_effort": "max"}
    assert models[2].options() == {}
    with pytest.raises(ProblemError):
        models[2].options("high")
    with pytest.raises(ProblemError):
        models[3].options(modality="image")


def test_repeated_cursor():
    def handler(request):
        return httpx.Response(200, json={"data": [], "has_more": True, "last_id": "end"})

    async def run():
        async with Client(transport=httpx.MockTransport(handler), key_loader=lambda _: KEY) as c:
            await c.discover()

    with pytest.raises(ProblemError, match="cursor"):
        asyncio.run(run())


@pytest.mark.parametrize(
    "code,error",
    [
        (429, "rate_limit"),
        (401, "authentication"),
        (403, "permission"),
        (503, "http_503"),
        (302, "http_302"),
        (402, "quota"),
    ],
)
def test_no_redirects_or_unmetered_retry(code, error):
    seen = []

    def handler(request):
        seen.append(request.url.host)
        return httpx.Response(
            code, json={"detail": KEY}, headers={"Location": "https://example.org"}
        )

    async def run():
        async with Client(transport=httpx.MockTransport(handler), key_loader=lambda _: KEY) as c:
            return await c.generate({"model": ROSTER["deepseek"]})

    r = asyncio.run(run())
    assert r.error == error and KEY not in r.model_dump_json()
    assert seen == ["os.openmathmodel.org"]


def test_transport_refusal_and_absent_usage():
    def msg(finish):
        return {"choices": [{"finish_reason": finish, "message": {"content": "draft"}}]}

    assert unpack(msg("stop")).usage is None
    assert unpack(msg("length")).status == "incomplete"
    assert unpack(msg("content_filter")).status == "refused"
    assert unpack({"output": [], "status": "incomplete"}, True).status == "incomplete"
    assert unpack({"output": [], "status": "failed"}, True).status == "unknown"
    assert (
        unpack(
            {
                "output": [],
                "status": "incomplete",
                "incomplete_details": {"reason": "content_filter"},
            },
            True,
        ).status
        == "refused"
    )

    async def run():
        def handler(request):
            raise httpx.ReadTimeout("SSE stalled")

        async with Client(transport=httpx.MockTransport(handler), key_loader=lambda _: KEY) as c:
            r = await c.generate({"model": ROSTER["deepseek"]})
            assert r.status == "unknown"
            with pytest.raises(ProblemError):
                await c.generate({"model": PROFESSOR})

    asyncio.run(run())


def test_truncated_wrong_model_is_not_a_lead():
    def reply(request):
        return httpx.Response(
            200,
            json={
                "model": ROSTER["inkling"],
                "choices": [{"message": {"content": "wrong family"}, "finish_reason": "length"}],
            },
        )

    async def run():
        async with Client(transport=httpx.MockTransport(reply), key_loader=lambda _: KEY) as c:
            return await c.generate({"model": ROSTER["deepseek"]})

    result = asyncio.run(run())
    assert result.error == "unverified_model" and not result.text


def test_redacted_receipts_and_inputs(book):
    def handler(request):
        assert request.url.path == "/v1/chat/completions"
        assert KEY not in request.content.decode()
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": KEY}, "finish_reason": "stop"}],
                "usage": {"debug": OTHER},
            },
        )

    async def run():
        async with Client(transport=httpx.MockTransport(handler), key_loader=lambda _: KEY) as c:
            with pytest.raises(ProblemError, match="binding"):
                await c.generate({"model": ROSTER["kimi"]})
            return await Scheduler(book, c).ask(
                "a", "author", ROSTER["deepseek"], "system", "problem"
            )

    answer = asyncio.run(run())
    assert KEY not in answer.text
    for p in book.path.rglob("*"):
        if p.is_file():
            assert KEY.encode() not in p.read_bytes() and OTHER.encode() not in p.read_bytes()
