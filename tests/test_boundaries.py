import asyncio
import json

import httpx
import pytest
from test_workflows import Script

from melvyna.cli import dispatch, parser, research_manifest
from melvyna.credentials import ProblemError
from melvyna.demo import demo_manifest
from melvyna.evaluation import freeze, make_plan, validate_plan
from melvyna.providers import ROSTER, Client, Receipt
from melvyna.report import export
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal
from melvyna.workflows import execute


def test_profile_and_compact_pilot(roster, dataset, tmp_path):
    referee = roster.pop(ROSTER["deepseek"])
    with pytest.raises(ProblemError, match="roster"):
        make_plan(roster, dataset, version=5)
    roster[referee.id] = referee
    roster.pop(ROSTER["kimi"])
    with pytest.raises(ProblemError, match="reasoning"):
        make_plan(roster, dataset, use_muse=False, effort="low")
    for m in roster.values():
        m.supported_reasoning_efforts = ["low", "high"]
    plan = make_plan(roster, dataset, use_muse=False, effort="low", compact=True)
    path = tmp_path / "plan.json"
    freeze(plan, path)
    assert validate_plan(path, roster, dataset) == plan
    log = Journal.create(plan, tmp_path)
    try:
        script = Script()
        asyncio.run(execute(Scheduler(log, script)))
        assert len(script.sent) == 24
        assert sum(p["model"] == ROSTER["glm"] for p in script.sent) == 4
        assert all(p["reasoning_effort"] == "low" for p in script.sent)
        assert all("repair" not in r["slot"] for r in log.rows())
        assert sum("referee" in r["role"] for r in log.rows()) == 8
        assert len(log.results()) >= 8
        root = export(log).parent
        template = root / "blind" / "grading-template.json"
        assert len(json.loads(template.read_text())) == 8
        template.write_text("operator edits")
        export(log)
        assert template.read_text() == "operator edits"
    finally:
        log.close()


@pytest.mark.parametrize("actual", [None, "unselected/model", ROSTER["inkling"]])
def test_wrong_response_identity(actual):
    def handler(request):
        return httpx.Response(
            200,
            json={
                "model": actual,
                "choices": [{"message": {"content": "claim"}, "finish_reason": "stop"}],
            },
        )

    async def run():
        async with Client(transport=httpx.MockTransport(handler), key_loader=lambda p: "test") as c:
            with pytest.raises(ProblemError):
                await c.generate({"model": "unselected/model"})
            referee = await c.generate({"model": ROSTER["deepseek"]})
            assert referee.error == "unverified_model"
            r = await c.generate({"model": ROSTER["glm"]})
            assert r.status == "unknown" and r.error == "unverified_model" and not r.text

    asyncio.run(run())


def test_roles_and_missing_credential(roster):
    args = parser().parse_args(
        [
            "run",
            "audit",
            "--problem",
            "examples/squares/problem.md",
            "--proof",
            "examples/squares/correct.md",
            "--live",
            "--author-family",
            "z-ai",
        ]
    )
    assert set(research_manifest(args, roster)["jobs"][0]["seats"].values()) == {
        ROSTER["inkling"],
        ROSTER["deepseek"],
    }
    args.author_family.append("deepseek")
    with pytest.raises(ProblemError, match="contributed"):
        research_manifest(args, roster)
    args.author_family = []
    args.allow_openai = True
    with pytest.raises(ProblemError, match="Mixed"):
        research_manifest(args, roster)


def test_no_overwrite(tmp_path):
    p = tmp_path / "existing"
    p.write_text("important")
    for path in (p, tmp_path / ".SECRETS" / "example", tmp_path / ".env.local"):
        with pytest.raises(ProblemError, match="output path"):
            asyncio.run(dispatch(parser().parse_args(["search", "topic", "--out", str(path)])))
    assert p.read_text() == "important"


def test_explanation_is_non_authoritative(roster, tmp_path):
    args = parser().parse_args(
        ["run", "research", "--problem", "examples/squares/problem.md", "--live"]
    )
    log = Journal.create(research_manifest(args, roster), tmp_path)
    try:
        script = Script()
        asyncio.run(execute(Scheduler(log, script)))
        result = log.result("result/research")
        assert len(script.sent) == 10 and log.call("research/1/attack") and result["version"] == 2
        assert "explanation" in result and result["text"] == "repaired"
        assert result["sha256"] == log.result("candidate/research/2")["sha256"]
        assert result["status"] == "candidate_proof" and result["closed"]
        assert len(result["review"]) == 2 and all(r["verdict"] == "pass" for r in result["review"])
        assert "explanation" not in json.dumps(result["ledger"])
    finally:
        log.close()


def test_lean_repair_rechecks_same_header(roster, tmp_path, monkeypatch):
    args = parser().parse_args(
        [
            "run",
            "formalize",
            "--problem",
            "examples/squares/problem.md",
            "--header",
            "examples/squares/Bound.lean.in",
            "--live",
        ]
    )
    log = Journal.create(research_manifest(args, roster), tmp_path)
    observed = []

    def isolated(kind, source):
        observed.append(source)
        return {"status": "ok", "output": "'squares_bound' depends on axioms: [propext]"}

    monkeypatch.setattr("melvyna.tooling.isolated", isolated)

    class LeanScript:
        outputs = iter(
            ["by sorry", "by\n  nlinarith [sq_nonneg (x - y)]", "Check equality separately."]
        )

        async def generate(self, payload, **kwargs):
            return Receipt(status="ok", actual=payload["model"], text=next(self.outputs))

    try:
        asyncio.run(execute(Scheduler(log, LeanScript())))
        assert len(log.rows()) == 3 and len(observed) == 1
        assert log.result("tool/formalize/1")["status"] == "rejected"
        result = log.result("result/formalize")
        assert result["mechanical"]["axioms_ok"] and result["status"] == "proposal"
        assert observed[0].startswith(log.manifest["jobs"][0]["header"].strip())
        assert "equality" in result["independent_check"]
    finally:
        log.close()


def test_unknown_receipt_cannot_approve(book):
    class NoReview:
        async def generate(self, payload, **kwargs):
            return Receipt(status="unknown", error="timeout")

    asyncio.run(execute(Scheduler(book, NoReview())))
    result = book.result("result/correct")
    assert result["review"] == "incomplete" and result["status"] == "blocked"
    assert not result.get("closed")
    assert result["text"] == demo_manifest()["jobs"][0]["proof"]
    asyncio.run(execute(Scheduler(book, NoReview())))
    assert len(book.rows()) == 4
