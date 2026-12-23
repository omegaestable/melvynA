import asyncio
import json
from pathlib import Path

import pytest
from test_core import blocker
from test_workflows import Script

from melvyna.cli import dispatch, parser, research_manifest
from melvyna.credentials import ProblemError
from melvyna.evaluation import freeze, make_plan, validate_plan
from melvyna.providers import PROFESSOR, ROSTER, Receipt
from melvyna.report import export, local_usage
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal
from melvyna.workflows import execute


def test_restricted_scope_is_separate(roster, dataset, tmp_path):
    with pytest.raises(ProblemError, match="hyperfield"):
        make_plan(roster, dataset, suite="firstproof-quotient")
    data = json.loads(dataset["batch3"])
    data["problems"][4]["latex"] = (
        r"Let $\mathbb{H}$ be a hyperfield with multivalued addition operator $\boxplus$. "
        r"Question $-xyz \boxplus -xyz \boxplus -xyz$."
    )
    dataset["batch3"] = json.dumps(data)
    plan = make_plan(roster, dataset, suite="firstproof-quotient", use_muse=False)
    path = tmp_path / "restricted.json"
    freeze(plan, path)
    assert validate_plan(path, roster, dataset) == plan
    for panels, expected in [("F", 5), ("R", 5), ("both", 10)]:
        reduced = make_plan(roster, dataset, suite="firstproof-quotient", councils=panels)
        assert reduced["limits"]["calls"] == expected
        freeze(reduced, path)
        assert validate_plan(path, roster, dataset) == reduced
    quick = make_plan(
        roster,
        dataset,
        use_muse=False,
        suite="firstproof-quotient",
        councils="R",
        quick=True,
        parallel=4,
    )
    freeze(quick, path)
    log = Journal.create(validate_plan(path, roster, dataset), tmp_path)
    try:
        client = Script()
        asyncio.run(execute(Scheduler(log, client)))
        assert len(client.sent) == 3 and log.remaining() == 0
        assert [row["role"] for row in log.rows()] == ["author", "referee_a", "referee_b"]
        assert len({row["model"] for row in log.rows()}) == 3
        assert log.result("result/B3-prob-005-quotient_R")["status"] == "disputed"
    finally:
        log.close()
    with pytest.raises(ProblemError):
        make_plan(roster, dataset, councils="both")
    assert plan["limits"]["calls"] == 12 and plan["compact"]
    assert {job["arm"] for job in plan["jobs"]} == {"S-deepseek", "S-inkling", "F", "R"}
    assert all(
        job["problem"].count("-xyz") == 3 and job["sha256"] != plan["parent_sha256"]
        for job in plan["jobs"]
    )
    log = Journal.create(plan, tmp_path)
    try:
        asyncio.run(execute(Scheduler(log, Script())))
        assert log.remaining() == 0
        assert plan["scope"] in export(log).read_text("utf8")
    finally:
        log.close()


@pytest.mark.parametrize(
    "reply,expected",
    [
        ("CONTINUE\nA newly discovered alternate route now avoids the missing bound.", 0),
        ("BLOCKED\nUnsure", 0),
        ("BLOCKED\nNeither route recovers uniformity over the required compact exhaustion.", 1),
    ],
)
@pytest.mark.parametrize("quota", [False, True])
def test_mixed_research_gate(roster, tmp_path, reply, expected, quota):
    problem = tmp_path / "question.md"
    problem.write_text(
        "A private statement. Establish the desired bound uniformly in the parameter."
    )
    path = tmp_path / "blocker.json"
    path.write_text(blocker().model_dump_json())
    args = parser().parse_args(
        [
            "run",
            "research",
            "--problem",
            str(problem),
            "--blocker",
            str(path),
            "--allow-openai",
            "--price-ceiling",
            "10",
            "50",
            "--professor-output",
            "8192",
            "--usd",
            "1",
            "--live",
        ]
    )
    m = research_manifest(args, roster)
    log = Journal.create(m, tmp_path)

    class ResearchScript(Script):
        consultations = 0

        async def generate(self, payload, *, professor=False, postdoc=False):
            assert postdoc == (payload["model"] == ROSTER["kimi"])
            if professor:
                assert payload["model"] == PROFESSOR
                assert "private statement" not in payload["input"]
                assert json.loads(payload["input"]) == {"blocker": blocker().model_dump()}
                self.consultations += 1
                if quota:
                    return Receipt(status="failed", error="quota")
                text = json.dumps(
                    {
                        "summary": "New sufficient lemma.",
                        "tasks": [
                            {
                                "id": "lemma",
                                "question": "Can the bound be proved by induction?",
                                "why_decisive": "It would cover all stages of the exhaustion.",
                                "expected_evidence": "A base case and an inductive step.",
                            }
                        ],
                    }
                )
                return Receipt(status="ok", text=text, actual=PROFESSOR)
            if postdoc:
                return Receipt(status="ok", text=reply, actual=payload["model"])
            return await super().generate(payload)

    try:
        client = ResearchScript()
        asyncio.run(execute(Scheduler(log, client)))
        assert client.consultations == expected
        assert len(log.rows()) == 10 + (1 if quota else 4) * expected
        if quota and expected:
            assert log.result("consultation/wave-1/error")["error"] == "quota"
            assert any(r["role"] == "author" for r in log.rows())
        assert sum("/professor-wave-1/" in row["slot"] for row in log.rows()) == (
            0 if quota else 2 * expected
        )
        assert log.result("result/research")["version"] == 2
        assert log.result("diagnosis")["confirmed"] is bool(expected)
        for row in log.rows():
            if row["role"].startswith("referee"):
                assert "New sufficient lemma." not in json.dumps(log.get(row["request"]))
        asyncio.run(execute(Scheduler(log, client)))
        assert client.consultations == expected
    finally:
        log.close()


def test_rotation_and_manual_assignment(roster, capsys):
    args = parser().parse_args(["bench", "rotations", "--checker", "deepseek"])
    asyncio.run(dispatch(args))
    grid = json.loads(capsys.readouterr().out)["rounds_by_case"]
    assert grid == [["inkling"]]
    command = ["run", "compute", "--problem", "examples/squares/problem.md", "--live"]
    for excluded in ("muse", "glm", "kimi"):
        with pytest.raises(SystemExit):
            parser().parse_args([*command, "--worker", excluded])
    args = parser().parse_args([*command, "--worker", "inkling", "--checker", "deepseek"])
    seats = research_manifest(args, roster)["jobs"][0]["seats"]
    assert seats == {"author": ROSTER["inkling"], "referee_a": ROSTER["deepseek"]}
    args.profile = "three-family"
    roster.pop(ROSTER["glm"])
    assert research_manifest(args, roster)["jobs"][0]["seats"] == seats
    args.worker = "deepseek"
    with pytest.raises(ProblemError):
        research_manifest(args, roster)


def test_grade_cli_and_private_bundle(roster, dataset, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    log = Journal.create(make_plan(roster, dataset, compact=True))
    try:
        asyncio.run(execute(Scheduler(log, Script())))
        root = export(log).parent
        template = root / "blind" / "grading-template.json"
        rows = json.loads(template.read_bytes())
        assert len(rows) == 8
        path = Path("assessments.json")
        for item in rows:
            item["scores"] = [{"C": -1, "A": 0, "E": 1}, {"C": 0, "A": 0, "E": 1}]
        args = parser().parse_args(["bench", "score", log.id, "--grades", str(path)])
        path.write_text(json.dumps(rows[:-1]))
        with pytest.raises(ProblemError):
            asyncio.run(dispatch(args))
        path.write_text(json.dumps(rows))
        asyncio.run(dispatch(args))
        result = json.loads((root / "human-scores.json").read_bytes())
        assert json.loads((root / "summary.json").read_bytes())["grading"] == "graded"
        assert result["F"]["wrong_full_claims"] == 2
        assert result["R"]["mean"]["C"] == -0.5
        assert result["S-deepseek"]["graded_only"] == 2
        assert all(not entry["scores"] for entry in json.loads(template.read_bytes()))
    finally:
        log.close()


def test_concurrent_independent_arms(roster, dataset, tmp_path):
    class Metered(Script):
        active = peak = 0

        async def generate(self, payload, **kwargs):
            self.active += 1
            self.peak = max(self.peak, self.active)
            try:
                await asyncio.sleep(0.002)
                reply = await super().generate(payload, **kwargs)
                reply.usage = {"prompt_tokens": 7, "completion_tokens": 11}
                return reply
            finally:
                self.active -= 1

    plan = make_plan(roster, dataset, parallel=4)
    log = Journal.create(plan, tmp_path)
    try:
        client = Metered()
        asyncio.run(execute(Scheduler(log, client)))
        assert client.peak == 4 and log.remaining() == 0
        assert all(
            log.result("result/" + j["id"])["status"] in ("one_shot", "candidate_proof")
            for j in plan["jobs"]
        )
        summary = local_usage(tmp_path)
        assert summary["attempts"] == 36 and summary["usage_missing"] == 0
        assert summary["known_input"] == 7 * 36 and summary["known_output"] == 11 * 36
        assert all(m["pending"] == 0 for m in summary["models"].values())
        with pytest.raises(ProblemError):
            make_plan(roster, dataset, parallel=0)
    finally:
        log.close()


def test_fast_research(roster, tmp_path):
    for model in roster.values():
        model.supported_reasoning_efforts = ["low", "high"]
    args = parser().parse_args(
        [
            "run",
            "research",
            "--quick",
            "--profile",
            "three-family",
            "--problem",
            "examples/squares/problem.md",
            "--live",
        ]
    )
    log = Journal.create(research_manifest(args, roster), tmp_path)
    try:
        client = Script()
        asyncio.run(execute(Scheduler(log, client)))
        assert len(client.sent) == 3 and all(r["reasoning_effort"] == "low" for r in client.sent)
        assert client.sent[0]["model"] == ROSTER["inkling"]
        assert len({r["model"] for r in client.sent}) == 3
        assert log.result("result/research")["status"] == "disputed"
        args.allow_openai = True
        with pytest.raises(ProblemError):
            research_manifest(args, roster)
    finally:
        log.close()
