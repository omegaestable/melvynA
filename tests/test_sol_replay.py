"""Offline checks for the opt-in Sol replay."""

import asyncio
import json
import runpy
from decimal import Decimal
from pathlib import Path

import httpx
import pytest

from melvyna.credentials import ProblemError
from melvyna.providers import Client
from melvyna.storage import digest


def test_sol_replay(tmp_path):
    script = runpy.run_path(str(Path(__file__).parents[1] / "examples/hyperfield/postdocs.py"))
    assert (
        digest(script["requests"]())
        == "b68ec997fd49b20123814d2bee94f7675772b6552a59bed11b1e45957aab9b2e"
    )
    seen = []

    def respond(request):
        assert request.url.host == "api.openai.com"
        assert request.headers["authorization"] == "Bearer fake-openai"
        if request.method == "GET":
            return httpx.Response(200, json={"data": [{"id": "gpt-6.2-sol"}]})
        req = json.loads(request.content)
        assert req["model"] == "gpt-6.2-sol" and req["reasoning"] == {"effort": "xhigh"}
        assert not req["store"] and req["max_output_tokens"] == 40000
        seen.append(req["input"])
        return httpx.Response(
            200,
            json={
                "status": "completed",
                "model": req["model"] if len(seen) < 4 else "wrong",
                "output": [
                    {"type": "message", "content": [{"type": "output_text", "text": "draft"}]}
                ],
            },
        )

    async def exercise():
        async with Client(
            transport=httpx.MockTransport(respond), key_loader=lambda name: "fake-" + name
        ) as client:
            dest = tmp_path / "trial"
            for cap in ("2.91", "NaN"):
                with pytest.raises(ProblemError):
                    await script["run"](client, dest, Decimal(cap))
            assert not seen
            await script["run"](client, dest, Decimal("2.912"))
            with pytest.raises(FileExistsError):
                await script["run"](client, dest, Decimal("2.912"))
            assert len(seen) == len(set(seen)) == 4
            assert len(list(dest.glob("*.md"))) == 3
            assert json.loads((dest / "3.json").read_text())["error"] == "model_mismatch"

    asyncio.run(exercise())
