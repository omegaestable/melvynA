import asyncio
import json

import httpx
import pytest
from test_core import blocker
from test_workflows import Script

from melvyna.cli import parser, research_manifest
from melvyna.credentials import ProblemError, load_key, parse_key
from melvyna.platform import status
from melvyna.providers import OM, ROSTER, Receipt
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal
from melvyna.workflows import execute


def test_platform_isolation(monkeypatch):
    token = "nuc_oc_" + "x" * 20
    monkeypatch.setenv("OPENMATHOS_PLATFORM_KEY", token)
    assert load_key("platform") == token
    assert parse_key("platform", "Local label\n" + token) == token
    for header in (token, "nuc_ak_other", "sk-other", "Bearer other", "---", "two\nlines"):
        with pytest.raises(ProblemError):
            parse_key("platform", header + "\n" + token)
    with pytest.raises(ProblemError):
        parse_key("openmathos", token)
    with pytest.raises(ProblemError):
        parse_key("platform", "nuc_ak_" + "x" * 20)

    def respond(req):
        assert req.headers["authorization"] == "Bearer " + token
        assert req.method == "POST"
        if str(req.url) == OM + "/orgs":
            if req.content != b"{}":
                assert json.loads(req.content) == {"after": "cursor"}
                return httpx.Response(200, json={"orgs": [{"name": "Costa Rica", "id": "target"}]})
            return httpx.Response(200, json={"orgs": [], "next": "cursor"})
        if str(req.url) == OM + "/org_projects":
            assert json.loads(req.content) == {"team": "target"}
            return httpx.Response(200, json={"projects": [{"id": "hidden", "name": "melvynA"}]})
        assert str(req.url) == OM + "/model_catalog"
        return httpx.Response(
            200, json={"swarm_models": [ROSTER["kimi"]], "busy_swarm_models": [ROSTER["glm"]]}
        )

    result = asyncio.run(status(transport=httpx.MockTransport(respond)))
    assert result["ultramath_swarm"]["glm"] == "busy"
    assert result["ultramath_swarm"]["kimi"] == "offered"
    assert "hidden" not in str(result)
    with pytest.raises(ProblemError, match="HTTP 302"):
        asyncio.run(
            status(
                transport=httpx.MockTransport(
                    lambda r: httpx.Response(302, headers={"Location": "https://example.org"})
                )
            )
        )


def test_postdoc_without_openai(tmp_path, roster):
    problem = tmp_path / "problem.md"
    problem.write_text("Prove a uniform bound.")
    packet = tmp_path / "blocker.json"
    packet.write_text(blocker().model_dump_json())
    args = parser().parse_args(
        ["run", "research", "--live", "--problem", str(problem), "--blocker", str(packet)]
    )
    m = research_manifest(args, roster)
    assert not m["allow_openai"]

    class Worker(Script):
        async def generate(self, payload, *, professor=False, postdoc=False):
            assert not professor
            if postdoc:
                return Receipt(
                    status="ok",
                    actual=ROSTER["kimi"],
                    text="BLOCKED\nThe uniform bound still fails at the boundary of the compact set.",
                )
            return await super().generate(payload)

    log = Journal.create(m, tmp_path)
    try:
        asyncio.run(execute(Scheduler(log, Worker())))
        assert log.result("diagnosis")["confirmed"]
        assert sum(r["role"] == "postdoc" for r in log.rows()) == 1
        draft = next(r for r in log.rows() if r["role"] == "author")
        assert "boundary of the compact set" in str(log.get(draft["request"]))
    finally:
        log.close()
    packet.write_text(
        blocker().model_copy(update={"routine_dependencies": ["notation"]}).model_dump_json()
    )
    with pytest.raises(ProblemError, match="Postdoc"):
        research_manifest(args, roster)
