"""Scripted plumbing tests with separate host-side mathematical controls."""

import asyncio
import json
import time
from contextlib import closing
from pathlib import Path

import pytest
from test_core import blocker

from melvyna import campaign as c
from melvyna import full_replay
from melvyna.credentials import ProblemError
from melvyna.proof_packet import Candidate, milestone
from melvyna.providers import PROFESSOR, ROSTER, SOL, Receipt
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal, digest, encode

ROOT = Path(__file__).resolve().parents[1] / "examples" / "olympiad"
ORIGINAL, SHIFTED = [
    (ROOT / (f + ".md")).read_text(encoding="utf8") for f in ("imo1988-6", "shifted")
]
DESCENT = """Assume a nonsquare integer quotient k>0 and choose a positive pair of least sum with
this property, a>=b by symmetry. Put c=kb-a. Then ac=b^2-k and
c^2+b^2=k(cb+1) by expansion. Thus cb+1>0, so the integer c>=0.
If c=0 then k=b^2, impossible. Hence 0<c<b^2/a<=b<=a. The pair (c,b)
has the same nonsquare quotient and smaller sum, a contradiction."""
WITNESS = (
    "Positive (3,1) gives 3^2+1^2=10 and 3*1+2=5. The quotient 2 lies strictly between 1 and 4."
)
PASS = encode(
    {
        "verdict": "pass",
        "hardest": DESCENT,
        "finding": "none",
        "test": "Verify the substitution",
        "checks": {"target": {"status": "verified", "reason": DESCENT}},
    }
)


def answer(q):
    proof = DESCENT if q == ORIGINAL else WITNESS
    return {
        "intent": "proof" if q == ORIGINAL else "disproof",
        "manuscript": proof,
        "best": proof,
        "gap": "none",
        "test": "Check denominator",
        "obligations": {
            "target": {
                "statement": q,
                "hypotheses": "positive integers and divisibility",
                "premises": [],
                "support": "derived",
                "derivation": proof,
                "locator": "",
            }
        },
    }


@pytest.fixture
def plan(roster):
    for m in roster.values():
        m.context_window = 262144
        m.supported_reasoning_efforts = ["high"]

    def build(
        cases=None,
        seed=42,
        usd=30,
        quota=1000,
        prices=c.RATES,
        agent_timeout=600,
        opening_timeout=480,
        case_seconds=2460,
        campaign_seconds=25200,
        team=False,
    ):
        return c.freeze(
            roster,
            {PROFESSOR: 300000, SOL: 300000},
            cases or {"one": ORIGINAL},
            seed,
            usd,
            quota,
            prices,
            agent_timeout=agent_timeout,
            opening_timeout=opening_timeout,
            case_seconds=case_seconds,
            campaign_seconds=campaign_seconds,
            team=team,
        )

    return build


def state(plans):
    return {
        "opening_protocol": 1,
        "plan_digest": digest(plans),
        "deadline": time.time() + 25200,
        "cases": {k: {} for k in plans},
    }


class Mock:
    def __init__(self, opening="ok", hard=False):
        self.calls = []
        self.opening = opening
        self.hard = hard

    async def generate(self, req, **kw):
        self.calls.append(req)
        await asyncio.sleep(0)
        model = req["model"]
        if "input" in req:
            if model == PROFESSOR and "original" in json.loads(req["input"]):
                assert req["max_output_tokens"] == 128000
                assert req["reasoning"] == {"effort": "max"} and not req["store"]
                data = json.loads(req["input"])
                assert list(data) == ["original"]
                if self.opening == "unknown":
                    return Receipt(status="unknown", error="timeout")
                text = encode(answer(data["original"])) if self.opening == "ok" else self.opening
            elif model == PROFESSOR:
                from test_collaboration import TASKS

                text = encode(TASKS)
            else:
                text = "A mathematical contribution for testing only."
        else:
            system = req["messages"][0]["content"]
            packet = json.loads(req["messages"][1]["content"])
            q = packet["original"]
            if system == c.REVIEW:
                assert set(packet) == {"original", "manuscript"}
                assert json.loads(packet["manuscript"]) == answer(q)
                text = PASS.replace(DESCENT.replace("\n", "\\n"), WITNESS) if q == SHIFTED else PASS
            elif system == c.SOLVE:
                text = encode(answer(q))
            elif kw.get("postdoc") and self.hard:
                text = blocker().model_dump_json()
            else:
                text = "A restricted argument only."
        return Receipt(actual=model, text=text, status="ok")


def test_budget_and_balance(plan):
    cases = {str(i): str(i) for i in range(10)}
    plans = plan(cases, usd=100)
    assert plans["0"]["reservations"] == {
        "openings": 81.92,
        "continuation": 12.168,
        "total": 94.088,
        "cap": 100,
    }
    authors = [m["tasks"]["analyst"]["model"] for m in plans.values()]
    assert authors.count(ROSTER["deepseek"]) == 5
    assert plans["0"]["worker_ceiling"] == 501
    assert plans == plan(cases, usd=100)
    for kwargs in ({"usd": 94.08799}, {"usd": float("nan")}, {"prices": None}, {"quota": 1}):
        with pytest.raises(ProblemError):
            plan(cases, **kwargs)
    with pytest.raises(ProblemError):
        plan({"q": "A" * 32000})
    m = {
        "pool": [ROSTER["deepseek"], ROSTER["inkling"]],
        "jobs": [{"rotation": 0}, {"rotation": 1}],
    }
    with pytest.raises(ProblemError):
        full_replay.enable(m, {})
    assert [j["rotation"] for j in m["jobs"]] == [0, 1]


def test_extended_timeouts_and_unbounded_opening(plan, tmp_path, monkeypatch):
    m = plan(agent_timeout=1800, opening_timeout=None, case_seconds=7380, campaign_seconds=75600)[
        "one"
    ]
    assert m["request_seconds"] == 1800
    assert m["opening_seconds"] is None
    assert m["limits"]["seconds"] == 7380
    assert m["campaign_seconds"] == 75600


def test_paired_controls(plan, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    plans = plan({"original": ORIGINAL, "shifted": SHIFTED})
    st = state(plans)
    mock = Mock()
    for _ in range(2):
        asyncio.run(c.drive(tmp_path, st, plans, mock))
    assert len(mock.calls) == 6
    for key, item in st["cases"].items():
        assert item["awaiting_human_grading"] and item["reviewed_candidate"]
        assert item["human_accepted"] is None and item["lean_checked"] is None
        with closing(Journal(item["run"])) as log:
            log.verify()
            assert log.call("opening")["reserve"] == c.OPENING_COST == 8.192
            rows = log.rows()[1:]
            assert len({r["model"] for r in rows}) == 2
            packets = [log.get(r["request"])["messages"][-1]["content"] for r in rows]
            assert packets[0] == packets[1]
            body = json.loads(packets[0])["manuscript"]
            assert log.result("reviewed")["sha256"] == digest(body)
            # Compare the entire proof against the independently inspected reference.
            assert json.loads(body)["manuscript"] == (DESCENT if key == "original" else WITNESS)
    assert divmod(3**2 + 1, 3 * 1 + 2) == (2, 0) and 1**2 < 2 < 2**2
    # Check both polynomial identities coefficientwise under c=kb-a.
    from collections import Counter

    # Coordinates are powers of a,b,k. c^2+b^2-k(cb+1) after expansion.
    terms = Counter({(0, 2, 2): 1, (1, 1, 1): -2, (2, 0, 0): 1, (0, 2, 0): 1, (0, 0, 1): -1})
    terms.subtract({(0, 2, 2): 1, (1, 1, 1): -1})
    assert terms == Counter({(2, 0, 0): 1, (0, 2, 0): 1, (1, 1, 1): -1, (0, 0, 1): -1})


@pytest.mark.parametrize(
    "opening", ["unknown", "malformed", encode(dict(answer(ORIGINAL), intent="partial"))]
)
def test_fallback(plan, tmp_path, monkeypatch, opening):
    monkeypatch.chdir(tmp_path)
    plans = plan()
    st = state(plans)
    mock = Mock(opening)
    asyncio.run(c.drive(tmp_path, st, plans, mock))
    with closing(Journal(st["cases"]["one"]["run"])) as log:
        assert log.result("reviewed")["slot"] == "draft-0"
        assert log.call("opening")["reserve"] == c.OPENING_COST
        assert not log.call("consult")
        assert log.call("postdoc")["model"] == ROSTER["kimi"]
        assert log.call("analyst")["model"] != log.call("draft-0/referee_a")["model"]
        assert log.call("draft-0/referee_b")["model"] == ROSTER["glm"]
        if opening != "unknown":
            assert (
                json.loads(log.get(log.call("analyst")["request"])["messages"][1]["content"])[
                    "unverified"
                ]["opening"]
                == opening
            )


def test_concurrent_continuation(plan, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    plans = plan({"one": ORIGINAL, "two": SHIFTED})
    st = state(plans)
    mock = Mock("partial", True)
    asyncio.run(c.drive(tmp_path, st, plans, mock))
    assert sum(r["model"] == SOL for r in mock.calls) == 3
    assert sum(r["model"] == PROFESSOR for r in mock.calls) == 3
    assert sum(item["reserved"] for item in st["cases"].values()) == pytest.approx(
        2 * c.OPENING_COST + 12.168
    )


@pytest.mark.parametrize("malformed", [False, True])
def test_team_tasks_and_reassessment(plan, tmp_path, monkeypatch, malformed):
    monkeypatch.chdir(tmp_path)
    plans = plan(team=True)
    assert plans["one"]["worker_ceiling"] == 55
    st = state(plans)

    class Team(Mock):
        async def generate(self, req, **kwargs):
            reply = await super().generate(req, **kwargs)
            if "Recompute both tests." in req.get("messages", [{}])[0].get("content", ""):
                reply.text = "TASK Q1: OPEN The endpoint still lacks a uniform estimate."
            if (
                malformed
                and req["model"] == PROFESSOR
                and "prior_waves" in json.loads(req["input"])
            ):
                reply.text = "incomplete advice"
            return reply

    mock = Team("partial", True)
    asyncio.run(c.drive(tmp_path, st, plans, mock))
    with closing(Journal(st["cases"]["one"]["run"])) as log:
        log.verify()
        req = next(
            req
            for req in mock.calls
            if req["model"] == PROFESSOR and "prior_waves" in json.loads(req["input"])
        )
        assert {"develop", "strengthen", "reassessment"} <= json.loads(req["input"])[
            "prior_waves"
        ].keys()
        assert log.call("synthesis")
        if malformed:
            assert not log.call("research/sol/wave-1") and not log.call("integration/postdoc")
            assert sum(r["model"] == SOL for r in mock.calls) == 2
            return
        for slot in (
            "research/sol/wave-1",
            "integration/bridge",
            "integration/countermodel",
            "integration/postdoc",
            "synthesis",
            "draft-0",
        ):
            req = log.get(log.call(slot)["request"])
            packet = json.loads(req["input"] if "input" in req else req["messages"][1]["content"])
            assert packet["task_list"]["tasks"][0]["id"] == "Q1"
        assert packet["unverified_task_outcomes"]["Q1"]["status"] == "OPEN"
        assert not log.result("integration/1")["missing"]
        assert "synthesis" in log.result("handoff/draft-0")["included"]


def test_recheck_keeps_exact_bytes_and_journal(plan, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    plans = plan()
    st = state(plans)

    class Fenced(Mock):
        async def generate(self, req, **kwargs):
            reply = await super().generate(req, **kwargs)
            if req.get("messages", [{}])[0].get("content") == c.REVIEW:
                reply.text = "\x60\x60\x60json\n" + reply.text + "\n\x60\x60\x60"
            return reply

    asyncio.run(c.drive(tmp_path, st, plans, Fenced()))
    with closing(Journal(st["cases"]["one"]["run"])) as log:
        before = log.results()
        result = c.recheck(log, export=True)
        assert result["passes_current_gate"] and result["obligations"] == 1
        assert (
            digest(Path(result["export"]).with_name("reviewed-packet.txt").read_bytes())
            == result["candidate"]
        )
        assert before == log.results()
        with pytest.raises(ProblemError):
            c.recheck(log, "draft-0")
    for text in (
        PASS + PASS,
        PASS + "\ntrailing",
        PASS.replace('"checks":', '"checks":{},"checks":'),
        PASS.replace('"target":', '" target":'),
    ):
        with pytest.raises(ValueError):
            c.parse_packet(c.Report, text)


def test_pending_intent(plan, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    m = plan()["one"]
    req = c.opening_request(ORIGINAL)
    with closing(Journal.create(m)) as log:
        log.reserve("opening", "opening", req, c.OPENING_COST)
    mock = Mock()
    with closing(Journal(log.id)) as resumed:
        with pytest.raises(ProblemError, match="Pending"):
            asyncio.run(Scheduler(resumed, mock).opening())
        assert resumed.rows()[0]["reserve"] == c.OPENING_COST and not mock.calls


def test_imported_cabling_classification():
    q = "Decide the reducible surgery assertion for an L-space knot."
    data = answer(q)
    data.update(
        intent="proof",
        best="Every such knot is a cable.",
        test="Derive the classification.",
        manuscript="By the cabling classification for reducible surgery the assertion follows.",
    )
    data["obligations"]["target"].update(premises=["classification"], derivation=data["manuscript"])
    data["obligations"]["classification"] = {
        "statement": "Reducible surgery implies a cable knot.",
        "hypotheses": "Nontrivial L-space knot in S^3",
        "support": "cited",
        "locator": "",
        "derivation": "Standard input",
        "premises": [],
    }
    text = encode(data)
    reports = [
        {"family": f, "statement": digest(q), "candidate": digest(text), "report": json.loads(PASS)}
        for f in ("a", "b")
    ]
    for review in reports:
        review["report"]["checks"]["classification"] = {
            "status": "verified",
            "reason": "The manuscript calls this a standard classification.",
        }
    assert not milestone(q, text, reports, set())
    for _ in range(2):
        with pytest.raises(ValueError):
            c.Report.model_validate_json(
                "VERDICT: PASS\nCRUX: I accept the standard classification of reducible surgery."
                "\nFINDING: NONE\nTEST: Verify the slope"
            )
    data["obligations"]["classification"]["premises"] = ["target"]
    with pytest.raises(ValueError):
        Candidate.model_validate(data)


def test_disagreement_and_repair(plan, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    plans = plan()
    st = state(plans)

    class Repair(Mock):
        version = 0

        async def generate(self, req, **kw):
            if "messages" in req and req["messages"][0]["content"] == c.REVIEW:
                self.calls.append(req)
                data = json.loads(req["messages"][1]["content"])
                assert set(data) == {"original", "manuscript"}
                report = json.loads(PASS)
                if req["model"] == ROSTER["glm"] and self.version < 2:
                    report.update(verdict="gap", finding="Justify the sign of c")
                return Receipt(actual=req["model"], status="ok", text=encode(report))
            r = await super().generate(req, **kw)
            if "messages" in req and req["messages"][0]["content"] == c.SOLVE:
                self.version += 1
                return r.model_copy(
                    update={
                        "text": encode(
                            dict(answer(ORIGINAL), test=f"Check positivity {self.version}")
                        )
                    }
                )
            return r

    mock = Repair()
    asyncio.run(c.drive(tmp_path, st, plans, mock))
    with closing(Journal(st["cases"]["one"]["run"])) as log:
        assert log.result("reviewed")["slot"] == "draft-1"
        assert log.call("attack-1")
        assert not log.call("attack-2")
        drafts = set()
        for version in ("opening", "draft-0", "draft-1"):
            a, b = log.result("reviews/" + version)
            assert a["candidate"] == b["candidate"]
            drafts.add(a["candidate"])
        assert len(drafts) == 3
        assert "reviewer disagreement" in (tmp_path / "one" / "evidence.md").read_text(
            encoding="utf8"
        )


def test_strict_review_gate():
    text = encode(answer(ORIGINAL))
    reports = [
        {
            "family": f,
            "statement": digest(ORIGINAL),
            "candidate": digest(text),
            "report": json.loads(PASS),
        }
        for f in ("a", "b")
    ]
    assert milestone(ORIGINAL, text, reports, set())
    assert not milestone(ORIGINAL, text, reports, {"a"})
    reports[0]["candidate"] = "stale"
    assert not milestone(ORIGINAL, text, reports, set())
    reports[0]["candidate"] = digest(text)
    reports[0]["report"]["checks"]["target"]["status"] = "lead"
    assert not milestone(ORIGINAL, text, reports, set())
    b = blocker()
    b.attempts = {"sieve 1": "loss of uniformity", "sieve 2": "loss of uniformity again"}
    assert not c.distinct_methods(b)


def test_cancelled_opening_and_race(plan, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    m = plan()["one"]

    class Interrupted(Mock):
        async def generate(self, req, **kw):
            self.calls.append(req)
            ready.set()
            await asyncio.Event().wait()

    mock = Interrupted()
    ready = asyncio.Event()

    async def race(log):
        scheduler = Scheduler(log, mock)
        task = asyncio.create_task(scheduler.opening())
        await ready.wait()
        with closing(Journal(log.id)) as other:
            assert other.call("opening")["status"] == "pending"
            with pytest.raises(ProblemError, match="Pending"):
                await Scheduler(other, mock).opening()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert (await Scheduler(log, mock).opening()).status == "unknown"
        assert len(mock.calls) == 1
        assert log.call("opening")["reserve"] == c.OPENING_COST

    with closing(Journal.create(m)) as log:
        asyncio.run(race(log))


def test_cli_resume_preserves_draw(tmp_path, monkeypatch, roster, plan):
    import argparse

    from melvyna import firstproof as fp
    from melvyna.report import export

    monkeypatch.chdir(tmp_path)
    mock = Mock()

    async def workers(self):
        return roster

    async def paid(self, ids):
        return dict.fromkeys(ids, 300000)

    async def generate(self, req, **kwargs):
        return await mock.generate(req, **kwargs)

    monkeypatch.setattr(fp.Client, "discover", workers)
    monkeypatch.setattr(fp.Client, "discover_paid", paid)
    monkeypatch.setattr(fp.Client, "generate", generate)
    monkeypatch.setattr(fp, "inputs", lambda _: ({}, {"original": ORIGINAL, "shifted": SHIFTED}))
    args = argparse.Namespace(
        grades=None,
        resume=None,
        sample_size=2,
        seed=23,
        live=True,
        allow_openai=True,
        full=True,
        fetch=False,
        usd=30,
        project_calls=101,
        confirm_prices=c.RATES,
    )
    asyncio.run(fp.main(args))
    (folder,) = fp.ROOT.iterdir()
    saved = json.loads((folder / "state.json").read_text(encoding="utf8"))
    args.resume = folder.name
    args.sample_size = args.seed = None
    asyncio.run(fp.main(args))
    assert len(mock.calls) == 6
    with closing(Journal(saved["cases"]["original"]["run"])) as log:
        assert DESCENT in export(log).read_text(encoding="utf8")
    args.usd = 31
    with pytest.raises(ProblemError, match="plans changed"):
        asyncio.run(fp.main(args))
    assert len(mock.calls) == 6


def test_crlf_trusted_header():
    from melvyna.tooling import lean_source

    header = "import Mathlib\r\ntheorem fixed (p : Prop) : p -> p :=\r\n"
    assert lean_source(header, "by intro h; exact h")[1].startswith(header.rstrip())
