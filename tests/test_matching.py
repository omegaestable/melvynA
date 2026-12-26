"""Offline end-to-end grading fixtures. Synthetic marks carry no mathematical evidence."""

import asyncio
from contextlib import closing

import pytest
from test_campaign import ORIGINAL, SHIFTED, Mock, plan, state  # noqa: F401
from test_research_team import Q, Research

from melvyna import campaign, cli, firstproof, ladder, matching, native
from melvyna.credentials import ProblemError
from melvyna.domain import parse_review
from melvyna.scheduler import Scheduler
from melvyna.storage import HOME, Journal, digest, encode, save, write
from melvyna.workflows import execute


def test_frozen_screen_and_review_syntax(roster):
    for model in roster.values():
        model.supported_reasoning_efforts = ["high"]
    rows = [{"problem_id": "q", "domain": "qe", "problem": Q}]
    old = ladder.plan(roster, rows, count=1, version=9)
    new = ladder.plan(roster, rows, count=1)
    assert new["version"] == 10 and "review_format" not in old
    assert (
        "STATUS: PROOF" in new["team"]["cleaner"]
        and "identical STATUS line" in old["team"]["cleaner"]
    )
    for m in (old, new):
        assert ladder.validate({"plan": m, "digest": digest(m)}, roster, rows) == m
    text = "VERDICT: PASS\nCRUX: Reconstruct the whole implication from the exact statement.\nFINDING: NONE.\n\nTEST: Check all signs."
    args = (Q, "body", "referee_a", "test")
    assert parse_review(text, *args).verdict == "uncertain"
    current = parse_review(text, *args, review_format=2)
    assert current.verdict == "pass" and current.finding == "NONE"
    for objection in ("NONE. But the theorem is false.", "NONE..", "A gap"):
        assert (
            parse_review(text.replace("NONE.", objection), *args, review_format=2).verdict
            == "uncertain"
        )


def test_screen_blind_match(tmp_path, roster, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for m in roster.values():
        m.supported_reasoning_efforts = ["high"]
    rows = [{"problem_id": "q", "domain": "qe", "problem": Q}]
    monkeypatch.setattr(ladder, "statements", lambda: rows)
    m = ladder.plan(roster, rows, count=1)
    save(tmp_path / "m.json", {"plan": m, "digest": digest(m)})
    with closing(Journal.create(m)) as log:
        asyncio.run(execute(Scheduler(log, Research(m))))
    trial = "a" * 16
    path = HOME / "native" / trial
    packet = native.swarm_request(native.question_packet(Q), 8, 10)
    save(path / "inputs.json", [packet])
    save(path / "0.json", {"status": "coordinator_only", "answer": "private", "records": []})
    args = ["bench", "match", "--manifest", "m.json", "--run", log.id, "--native", trial]

    def invoke(*extra):
        return asyncio.run(cli.dispatch(cli.parser().parse_args(args + list(extra))))

    report = invoke()
    assert report["pairs"][0]["scored"] == 0
    assert report["scores"]["ultramath"]["blocked"] == 1
    assert report["scores"]["team"]["missing"] == 1
    blind = next(HOME.glob("matches/*/*/blind"))
    assert len(list(blind.glob("*.md"))) == 2
    assert next(HOME.glob("matches/*/questions/01.md")).read_bytes() == Q.encode()
    for p in blind.glob("*.md"):
        assert "private" not in p.read_text() and "referee" not in p.read_text()
    marks = {
        r["paper"]: {"C": int(r["arm"] == "team"), "E": 0, "A": 1}
        for r in report["rows"]
        if "paper" in r
    }
    for grader in ["a", "b"]:
        save(tmp_path / grader, {"grader": grader, "papers": marks})
    with pytest.raises(ProblemError, match="distinct"):
        invoke("--grades", "a", "a")
    result = invoke("--grades", "a", "b")
    assert result["pairs"][0]["gained_correct"] == ["q"]
    assert result["pairs"][1]["unscored"] == ["q"]
    assert result["pairs"][0]["mean_C_delta"] == 1
    write(next(blind.glob("*.md")), "edited")
    with pytest.raises(ProblemError, match="Changed blind"):
        invoke("--grades", "a", "b")
    with pytest.raises(ProblemError, match="Duplicate"):
        invoke(trial)
    with pytest.raises(ProblemError, match="unmatched"):
        invoke("--members", "7")
    m["selection"]["split"] = "holdout"
    save(tmp_path / "m.json", {"plan": m, "digest": digest(m)})
    with pytest.raises(ProblemError, match="screen only"):
        invoke()


@pytest.mark.parametrize("opening", ["ok", "unknown", "malformed"])
def test_opening_inclusive_no_extra_dispatch(tmp_path, monkeypatch, plan, opening):  # noqa: F811
    monkeypatch.chdir(tmp_path)
    cases = {"one": ORIGINAL, "two": SHIFTED}
    plans = plan(cases)
    st = state(plans)
    st["sample"] = {"batch": 3, "cases": list(cases), "seed": 0}
    st["digest"] = digest([st["sample"], plans])
    mock = Mock(opening)
    run = "1" * 16
    path = HOME / "firstproof" / run
    save(path / "plans.json", plans)
    asyncio.run(campaign.drive(path, st, plans, mock))
    calls = len(mock.calls)
    rows = list(matching.campaign_rows(cases, run))
    scores = matching.bundle(tmp_path, cases, rows, [])
    assert (
        calls
        == len(mock.calls)
        == sum(r["resources"]["attempts"] for r in rows if r["arm"] == "campaign")
    )
    assert scores["astra_opening"]["blocked"] == (2 if opening == "unknown" else 0)
    assert scores["campaign"]["missing"] == 2
    assert len(list((tmp_path / "blind").glob("*.md"))) == (4 if opening == "malformed" else 2)
    if opening == "ok":
        assert rows[0]["paper"] == rows[1]["paper"]
        assert rows[1]["stage"] == "opening"
    else:
        assert rows[1]["stage"] == "draft-0"
    st["cases"]["one"]["arms"]["collaborative"]["sha256"] = "wrong"
    save(path / "state.json", st)
    with pytest.raises(ProblemError, match="differs"):
        list(matching.campaign_rows(cases, run))


def test_native_answer_requires_matching_end_and_route(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    trial = "2" * 16
    root = HOME / "native" / trial
    packet = native.swarm_request(native.question_packet(Q), 8, 10)
    save(root / "inputs.json", [packet])
    save(root / "intent.json", {"members": 8, "minutes": 10})
    save(root / "project.json", {"team": "t", "project": "p"})
    model = native.MODEL
    records = [
        {"kind": "tool_call", "name": "ultramath_start", "call_id": "c"},
        {
            "kind": "tool_result",
            "call_id": "c",
            "summary": encode({"model": model, "members": ["m"], "swarm": "s"}),
        },
        {"kind": "ultramath_ended", "swarm": "s"},
        {"kind": "model_call", "served_by": model, "finish_reason": "stop"},
        {"kind": "assistant", "text": "proposal"},
        {"kind": "turn_complete"},
    ]
    branch = {
        "input": digest(packet),
        "message_id": "m",
        "records": records,
        "status": "swarm_answer",
        "model": model,
        "subagent_model": model,
        "reasoning_mode": "ultramath",
        "reasoning_effort": "max",
        "answer": "proposal",
    }
    save(root / "0.json", branch)
    (row,) = matching.native_rows({"q": Q}, [trial], 8, 10)
    with pytest.raises(ProblemError, match="budget"):
        list(matching.native_rows({"q": Q}, [trial], 8, 10, startup_seconds=300))
    with pytest.raises(ProblemError, match="600"):
        list(matching.native_rows({"q": Q}, [trial], 8, 10, startup_seconds=-1))
    assert row["text"] == "proposal" and row["resources"]["reported_members"] == 1
    disclosure = "## Swarm report\n\nThe swarm finished with 1 submission.\n\n"
    branch["answer"] = records[4]["text"] = "proposal\n\n" + disclosure + "Unresolved gap."
    save(root / "0.json", branch)
    (masked,) = matching.native_rows({"q": Q}, [trial], 8, 10)
    assert masked["text"] == "proposal\n\nUnresolved gap."
    assert masked["omitted_disclosure"]["sha256"] == digest(disclosure)
    assert not native.summarize([records[2], *records[:2], *records[3:]])["swarm_completed"]
    assert not native.summarize([*records[:2], records[3], records[2], *records[4:]])[
        "swarm_completed"
    ]
    records[2]["swarm"] = "other"
    save(root / "0.json", branch)
    with pytest.raises(ProblemError, match="unconfirmed"):
        list(matching.native_rows({"q": Q}, [trial], 8, 10))


def test_fixed_batch_and_historical_targets():
    cases = {f"B{b}-prob-{i:03}": str(i) for b in range(1, 4) for i in reversed(range(1, 11))}
    batch = firstproof.batch_three(cases)
    assert list(batch.values()) == list(map(str, range(1, 11)))
    assert all(key.startswith("B3-") for key in batch)
    for arm, total in [("ProofCouncil", 9), ("GPT-6 Astra", 7)]:
        assert sum(x >= 0.5 for x in matching.HISTORICAL[arm]) == total


def test_batch_three_round_trip(tmp_path, monkeypatch, roster, plan):  # noqa: F811
    import argparse

    monkeypatch.chdir(tmp_path)
    cases = {f"B{b}-prob-{i:03}": f"Question {b}/{i}" for b in range(1, 4) for i in range(1, 11)}
    monkeypatch.setattr(firstproof, "inputs", lambda *a: ({}, cases))
    mock = Mock()

    async def workers(self):
        return roster

    async def paid(self, ids):
        return dict.fromkeys(ids, 300000)

    async def generate(self, req, **kwargs):
        return await mock.generate(req, **kwargs)

    monkeypatch.setattr(firstproof.Client, "discover", workers)
    monkeypatch.setattr(firstproof.Client, "discover_paid", paid)
    monkeypatch.setattr(firstproof.Client, "generate", generate)
    args = argparse.Namespace(
        batch3=True,
        grades=None,
        resume=None,
        sample_size=None,
        seed=None,
        live=True,
        allow_openai=True,
        full=True,
        fetch=False,
        usd=100,
        project_calls=514,
        team=True,
        confirm_prices=campaign.RATES,
    )
    asyncio.run(firstproof.main(args))
    (root,) = firstproof.ROOT.iterdir()
    args.resume = root.name
    with pytest.raises(ProblemError, match="new full"):
        asyncio.run(firstproof.main(args))
    args.batch3 = args.team = False
    asyncio.run(firstproof.main(args))
    report = matching.compare(None, root.name, [], 8, 10, [])
    assert len(mock.calls) == 30
    assert len(report["rows"]) == 30 and report["pairs"][0]["assigned"] == 10
    assert report["scores"]["ultramath"]["blocked"] == 10
    assert report["scores"]["astra_opening"]["missing"] == 10
    assert all("ProofCouncil" not in encode(req) for req in mock.calls)
