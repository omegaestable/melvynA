import asyncio
import json

import pytest
from test_core import blocker
from test_workflows import Script

from melvyna.cli import parser, research_manifest
from melvyna.credentials import ProblemError
from melvyna.evaluation import freeze, make_plan, validate_plan
from melvyna.providers import PROFESSOR, ROSTER, Receipt
from melvyna.report import export, progress
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal, digest
from melvyna.workflows import diagnosis, execute, professor_task_list


@pytest.mark.parametrize("version", [7, 8])
def test_workshop_exchange_and_isolation(roster, dataset, tmp_path, version):
    m = make_plan(roster, dataset, suite="firstproof-workshop", parallel=4, version=version)
    path = tmp_path / "workshop.json"
    freeze(m, path)
    log = Journal.create(validate_plan(path, roster, dataset), tmp_path)

    class Student(Script):
        async def generate(self, payload, *, professor=False, postdoc=False):
            assert not professor
            system, data = [v["content"] for v in payload["messages"]]
            packet = json.loads(data)
            assert "sentinel" not in data
            final = "STATUS: PROOF" in system or "VERDICT:" in system
            assert payload["max_tokens"] == (24576 if final and version == 8 else 16384)
            if final:
                assert ("800 words" in system or "500 words" in system) == (version == 8)
            if postdoc:
                assert payload["model"] == ROSTER["kimi"]
                assert len(packet["attempts"]) == 1
                return Receipt(status="ok", text="KEEP: A useful step. TEST: An edge.")
            if "Take the " in system:
                assert "A useful step" in data
                return Receipt(status="ok", text="Student " + ("A" if "BUILD" in system else "B"))
            if "STATUS: PROOF" in system:
                assert all(word in data for word in ("Student A", "Student B", "A useful step"))
            elif "VERDICT:" in system:
                assert set(packet) == {"original", "manuscript"}
                assert "A useful step" not in data
            elif "Try to falsify" in system:
                return Receipt(status="failed", error="http_502", text="discard me")
            assert "discard me" not in data
            return await super().generate(payload)

    try:
        asyncio.run(execute(Scheduler(log, Student())))
        assert len(log.rows()) == 32 and not log.remaining()
        for job in m["jobs"]:
            result = log.result("result/" + job["id"])
            assert result["status"] == "disputed"
            assert len({r["candidate"] for r in result["review"]}) == 1
        asyncio.run(execute(Scheduler(log, None)))
        m["jobs"][0]["problem"] += " altered"
        freeze(m, path)
        with pytest.raises(ProblemError, match="Changed assignment"):
            validate_plan(path, roster, dataset)
    finally:
        log.close()


def test_workshop_reaudit_uses_exact_partial_and_excludes_contributors(
    roster, dataset, tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    parent = Journal.create(make_plan(roster, dataset, suite="firstproof-workshop"))
    panel = parent.manifest["jobs"][0]
    name = panel["id"]
    try:
        parent.checkpoint(
            f"candidate/{name}/1",
            {"text": "Partial result", "sha256": digest("Partial result"), "intent": "partial"},
        )
        parent.checkpoint(f"result/{name}", {"status": "partial"})
    finally:
        parent.close()
    flags = ["run", "audit", "--live", "--from-workshop", parent.id, name]
    with pytest.raises(ProblemError, match="frozen"):
        research_manifest(parser().parse_args([*flags, "--proof", "replacement"]), roster)
    m = research_manifest(parser().parse_args(flags), roster)
    assert set(m["jobs"][0]["seats"].values()) == {
        panel["seats"]["referee_a"],
        panel["seats"]["referee_b"],
    }
    log = Journal.create(m)
    try:
        client = Script()
        asyncio.run(execute(Scheduler(log, client)))
        result = log.result("result/audit")
        assert not result["closed"] and result["status"] == "partial"
        assert len(client.sent) == 2
        for request in client.sent:
            assert json.loads(request["messages"][-1]["content"]) == {
                "original": panel["problem"],
                "manuscript": "Partial result",
            }
    finally:
        log.close()


def test_unambiguous_postdoc_decision():
    reason = "Neither method covers the uniformity step on noncompact domains."
    for line, ready, confirmed in [
        ("**BLOCKED**", True, True),
        ("BLOCKED", False, False),
        ("CONTINUE", True, False),
        ("Possibly BLOCKED", True, False),
    ]:
        receipt = Receipt(status="ok", text=line + "\n" + reason)
        assert diagnosis(receipt, ready, blocker(), ROSTER["kimi"])["confirmed"] is confirmed


def test_feedback_only_continuation(roster, dataset, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    parent = Journal.create(make_plan(roster, dataset, suite="firstproof-workshop"))
    try:
        asyncio.run(execute(Scheduler(parent, Script())))
        panel = parent.manifest["jobs"][0]
        root = export(parent).parent
        assert (root / (panel["id"] + "-exchange.md")).exists()
        assert not list((root / "blind").glob("*exchange*"))
    finally:
        parent.close()
    packet = tmp_path / "blocker.json"
    packet.write_text(blocker().model_dump_json())
    flags = [
        "run",
        "research",
        "--live",
        "--from-workshop",
        parent.id,
        panel["id"],
        "--blocker",
        str(packet),
        "--professor-feedback-only",
        "--usd",
        "12",
        "--price-ceiling",
        "16",
        "60",
    ]
    with pytest.raises(ProblemError, match="explicit permission"):
        research_manifest(parser().parse_args(flags), roster)
    flags.append("--allow-openai")
    with pytest.raises(ProblemError, match="single consultation"):
        research_manifest(parser().parse_args([*flags, "--professor-waves", "2"]), roster)
    m = research_manifest(parser().parse_args(flags), roster)
    assert m["limits"]["calls"] == 12 and m["professor_mode"] == "feedback"
    assert m["jobs"][0]["problem"] == panel["problem"]
    assert m["jobs"][0]["seats"] == panel["seats"]
    brief = {
        "summary": "An unverified assessment.",
        "feedback": {
            "retained": "r" * 2200 + "surviving lemma",
            "failed_steps": "case split",
            "obstruction": "uniform estimate",
            "next_moves": "test small cases",
        },
        "tasks": [
            {
                "id": "q",
                "question": "Test the diagonal",
                "why_decisive": "singularity",
                "expected_evidence": "exact formula",
            }
        ],
    }
    for bad in ({**brief, "solution": "unrequested"}, {**brief, "feedback": {}}):
        with pytest.raises(ProblemError):
            professor_task_list(json.dumps(bad), require_feedback=True)

    class Advice(Script):
        consultations = 0
        assessments = 0

        async def generate(self, payload, *, professor=False, postdoc=False):
            if professor:
                self.consultations += 1
                assert payload["model"] == PROFESSOR and "Do not solve" in payload["instructions"]
                assert json.loads(payload["input"]) == {"blocker": blocker().model_dump()}
                return Receipt(status="ok", actual=PROFESSOR, text=json.dumps(brief))
            data = json.loads(payload["messages"][-1]["content"])
            if postdoc:
                self.assessments += 1
                if self.assessments == 1:
                    assert data["attempts"][0].startswith("build")
                    assert data["attempts"][1].startswith("test")
                else:
                    assert data["task_list"] == brief and len(data["attempts"]) == 5
                return Receipt(
                    status="ok",
                    actual=ROSTER["kimi"],
                    text="BLOCKED\nThe lemma remains open at the diagonal after both attempts.",
                )
            if "VERDICT:" in payload["messages"][0]["content"]:
                assert set(data) == {"original", "manuscript"}
            elif "task_list" in data:
                assert data["task_list"] == brief
            return await super().generate(payload)

    log = Journal.create(m)
    try:
        client = Advice()
        asyncio.run(execute(Scheduler(log, client)))
        asyncio.run(execute(Scheduler(log, client)))
        assert client.consultations == 1 and client.assessments == 2
        assert "1 Professor" in progress(log) and "diagnosis  blocked" in progress(log)
        assert not log.call("research/strategy")
        for slot in (
            "research/author",
            "research/professor-wave-1/reconstruct",
            "research/professor-wave-1/skeptic",
        ):
            assert "surviving lemma" in str(log.get(log.call(slot)["request"]))
        root = export(log).parent
        assert "surviving lemma" in (root / "feedback-1.md").read_text("utf8")
        meta = json.loads((root / "summary.json").read_bytes())
        assert set(meta["jobs"]["research"]["feedback_recipients"]["1"]) == {
            "research/author",
            "research/repair",
            "research/postdoc/wave-1",
            "research/professor-wave-1/reconstruct",
            "research/professor-wave-1/skeptic",
        }
        # Recover only an exact interrupted packet. A feedback owner cannot
        # authorize another comparison, even with a genuine Kimi diagnosis.
        interrupted = Journal.create(m)
        try:
            replay_client = Advice()
            asyncio.run(execute(Scheduler(interrupted, replay_client)))
            assert replay_client.consultations == 0 and replay_client.assessments == 1
            for changed in (False, True):
                clone = dict(m, feedback_comparison=log.id, continue_diagnosis=interrupted.id)
                if changed:
                    clone["limits"] = {**m["limits"], "usd": 11}
                recovered = Journal.create(clone)
                try:
                    asyncio.run(execute(Scheduler(recovered, replay_client)))
                    assert not recovered.rows()
                    assert bool(recovered.result("reused-diagnosis")) == (not changed)
                    assert replay_client.consultations == 0 and replay_client.assessments == 1
                finally:
                    recovered.close()
        finally:
            interrupted.close()
    finally:
        log.close()
