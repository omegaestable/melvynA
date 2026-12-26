"""User-visible control flow, reviewers, editorial recovery and retrospective accounting."""

import asyncio
import json
from contextlib import closing

import httpx
import pytest
from test_workflows import PASS

from melvyna import cli, ladder, native, team
from melvyna.collaboration import task_coverage
from melvyna.context import worker_limit
from melvyna.credentials import ProblemError
from melvyna.history import history
from melvyna.providers import ROSTER, Receipt
from melvyna.report import export
from melvyna.scheduler import Scheduler, worker_request
from melvyna.solution import eligible
from melvyna.storage import Journal, digest, encode, save
from melvyna.workflows import execute

Q = "For real x and y, prove (x+y)^2 <= 2(x^2+y^2)."
BASE = "The difference is the square (x-y)^2, nonnegative for real x and y."
EDITED = "Subtracting the left side from the right gives (x-y)^2 >= 0."
PARTIAL = (
    "BEST: The inequality holds for y=0.\n"
    "DERIVATION: For y=0 the right side minus the left side is x^2, which is nonnegative.\n"
    "GAP: Extend from y=0 to arbitrary real y.\nTEST: Compute the difference of the sides."
)


def manifest(tmp_path, roster):
    for model in roster.values():
        model.supported_reasoning_efforts = ["high"]
    path = tmp_path / "question.md"
    path.write_text(Q)
    m = cli.research_manifest(
        cli.parser().parse_args(
            ["run", "research", "--problem", str(path), "--author", "deepseek", "--live"]
        ),
        roster,
    )
    m["explain"] = False
    m["limits"]["calls"] -= 1
    team.expand(m)
    return m


class Research:
    def __init__(self, m, decision="KEEP", partial=False):
        self.m, self.decision, self.partial = m, decision, partial
        self.sent, self.packets = [], []

    async def generate(self, request, **kwargs):
        self.sent.append(request)
        system, body = (msg["content"] for msg in request["messages"])
        d = json.loads(body)
        assert d["original"] == Q
        assert "reference_solution" not in body
        prompts = self.m["team"]
        roles = self.m["solution"]
        if "VERDICT:" in system:
            assert set(d) == {"original", "manuscript"}
            self.packets.append((request["model"], body))
            text = PASS
        elif system == prompts["cleaner"]:
            assert d["baseline"] == BASE
            text = "STATUS: PROOF\n" + EDITED
        elif system == prompts["regression"]:
            assert d["edit"] == EDITED and d["baseline"] == BASE
            text = self.decision + "\nRecompute the square at the equality case x=y."
        elif system == roles["author"]:
            if "evidence" in d:
                assert {
                    "bridge",
                    "countermodel",
                    "synthesis",
                    "reverse",
                    "structure",
                    "extremal",
                    "strategy",
                    "skeptic",
                } == d["evidence"].keys()
            text = "STATUS: PARTIAL\n" + PARTIAL if self.partial else "STATUS: PROOF\n" + BASE
        elif system == roles["breakthrough"]:
            text = "Retain the square of the difference, including zero."
        elif system == roles["repair"]:
            assert "unverified_new_argument" in d
            text = "STATUS: PROOF\n" + BASE + " Equality holds exactly when x=y."
        else:
            if system in (prompts[k] for k in ("reverse", "structure", "extremal")):
                assert not d["evidence"]
            if system == prompts["synthesis"]:
                assert {"bridge", "countermodel"} <= d["evidence"].keys()
            text = "CLAIM: a useful local consequence\nDERIVATION: test the square at y=0."
        return Receipt(status="ok", text=text, actual=request["model"])


@pytest.mark.parametrize(
    "decision,expected",
    [
        ("KEEP", EDITED),
        ("RESTORE", BASE),
        ("ambiguous", BASE),
        ("RESEARCH", BASE + " Equality holds exactly when x=y."),
    ],
)
def test_team_full_path(tmp_path, roster, decision, expected):
    m = manifest(tmp_path, roster)
    assert m["limits"]["calls"] == 21
    client = Research(m, decision)
    with closing(Journal.create(m, tmp_path)) as log:
        asyncio.run(execute(Scheduler(log, client)))
        result = log.result("result/research")
        assert eligible(result, Q) and result["text"] == expected
        assert log.result("edition/research")["baseline"] == digest(BASE)
        assert len(client.packets) == 2 and len({body for _, body in client.packets}) == 1
        assert {mid for mid, _ in client.packets} == {ROSTER["glm"], ROSTER["inkling"]}
        assert json.loads(client.packets[0][1])["manuscript"] == expected
        assert all(r["model"] == ROSTER["deepseek"] for r in log.rows() if "/team/" in r["slot"])
        if decision == "RESEARCH":
            assert log.call("research/1/attack") and not log.call("research/1/referee_a")
        count = len(client.sent)
        asyncio.run(execute(Scheduler(log, client)))
        assert len(client.sent) == count
        assert "Editorial comparison" in export(log).read_text("utf8")
        log.verify()
    stats = history(tmp_path)
    assert stats["attempts"] == count and stats["journals"] == 1
    assert Q not in encode(stats) and BASE not in encode(stats)


def test_effort_and_input_agree_on_small_windows(roster, tmp_path):
    m = manifest(tmp_path, roster)
    mid = ROSTER["deepseek"]
    m["catalog"][mid]["context_window"] = 100000
    with closing(Journal.create(m, tmp_path)) as log:
        s = Scheduler(log, None)
        payload = worker_request(s, mid, "Test", {"original": Q})
        assert payload["max_tokens"] == 25000
        assert worker_limit(s, mid) + payload["max_tokens"] + 128 == 100000
        packet, omitted = team.pack(
            s, mid, "Test", {"original": Q}, {"large": "x" * 120000, "small": BASE}
        )
        assert packet["evidence"] == {"small": BASE} and set(omitted) == {"large"}


def test_ladder_disjoint_projection_freeze_and_blind_score(tmp_path, roster, monkeypatch):
    for m in roster.values():
        m.supported_reasoning_efforts = ["high"]
    raw = b"\n".join(
        encode(
            {
                "problem_id": f"p-{i}",
                "problem": Q + str(i),
                "domain": "qe",
                "reference_solution": "DO NOT SHARE",
            }
        ).encode()
        for i in range(15)
    )
    monkeypatch.setattr(ladder, "RAW", digest(raw))
    rows = ladder.project(raw)
    assert "DO NOT SHARE" not in encode(rows)
    assert not {r["problem"] for r in ladder.pool(rows, "qe", "screen")}.intersection(
        r["problem"] for r in ladder.pool(rows, "qe", "holdout")
    )
    m = ladder.plan(roster, rows)
    assert m["limits"]["calls"] == 68 and not m["allow_openai"]
    assert len({j["seats"]["author"] for j in m["jobs"]}) == 2
    assert [j["expanded"] for j in m["jobs"]] in (
        [True, False, False, True],
        [False, True, True, False],
    )
    assert ladder.validate({"plan": m, "digest": digest(m)}, roster, rows) == m
    m["limits"]["calls"] += 1
    with pytest.raises(ProblemError):
        ladder.validate({"plan": m, "digest": digest(m)}, roster, rows)
    with pytest.raises(ProblemError):
        ladder.project(raw + b" ")
    monkeypatch.chdir(tmp_path)
    m = ladder.plan(roster, [{"problem_id": "case", "problem": Q, "domain": "qe"}], count=1)
    client = Research(m)
    with closing(Journal.create(m)) as log:
        asyncio.run(execute(Scheduler(log, client)))
        report = export(log).parent
        template = json.loads((report / "blind/grading-template.json").read_bytes())
        assert len(template) == 2 and len(client.packets) == 4
        for r in template:
            assert "synthesis" not in (report / "blind" / (r["id"] + ".md")).read_text("utf8")
            r["scores"] = [{"C": 1, "E": 1, "A": 1}] * 2
        path = report / "submitted.json"
        save(path, template)
        cli.score(cli.parser().parse_args(["bench", "score", log.id, "--grades", str(path)]))
        scores = json.loads((report / "human-scores.json").read_bytes())
        assert scores["standard"]["correct"] == scores["team"]["correct"] == 1
        paired = json.loads((report / "paired.json").read_bytes())
        assert paired["scored_pairs"] == paired["ties"] == 1
        assert (
            paired["resources"]["team"]["attempts"]
            == paired["resources"]["standard"]["attempts"] + 8
        )


def test_blocked_blank_missing_and_loss_are_separate():
    from melvyna.evaluation import grade

    jobs = {}
    for case, state in enumerate(("blank", "blocked", "missing", "incorrect")):
        for arm in ("standard", "team"):
            status = state if state in ("blank", "blocked") and arm == "team" else "candidate_proof"
            score = 1 if arm == "standard" else -1
            jobs[f"{case}-{arm}"] = {
                "case": str(case),
                "arm": arm,
                "status": status,
                "scores": [] if state == "missing" else [{"C": score, "E": 0, "A": 1}] * 2,
            }
    out = ladder.comparison(jobs, grade(jobs.values()), [])
    assert (
        out["assigned_pairs"] == 4
        and out["blocked_pairs"] == ["1"]
        and out["awaiting_pairs"] == ["2"]
    )
    assert out["scored_pairs"] == out["standard_wins"] == 2 and out["mean_difference"] == -1.5


def test_task_duplicate_is_not_a_disposition():
    assert task_coverage([{"id": "t"}], "TASK t: OPEN first\nTASK t: RESOLVED other") == {}


@pytest.mark.parametrize("start,expected", [(True, "swarm_answer"), (False, "coordinator_only")])
def test_native_explicit_swarm_history(tmp_path, monkeypatch, start, expected):
    n = native.MODEL
    pages = [
        [
            {"kind": "tool_call", "call_id": "c", "name": "ultramath_start"},
            {
                "kind": "tool_result",
                "call_id": "c",
                "summary": encode({"swarm": "s", "model": n, "members": ["m1", "m2"]}),
            },
            {"kind": "model_call", "served_by": n, "finish_reason": "stop"},
            {"kind": "assistant", "text": "started"},
            {"kind": "turn_complete"},
        ],
        [
            {"kind": "ultramath_ended", "swarm": "s"},
            {"kind": "model_call", "served_by": n, "finish_reason": "stop"},
            {"kind": "assistant", "text": "A derivation"},
            {"kind": "turn_complete"},
        ],
    ]
    if not start:
        pages = [pages[1][1:]]
    sent = []

    def respond(req):
        route = req.url.path.split("/")[-1]
        sent.append(route)
        data = json.loads(req.content)
        if route == "chat_say":
            assert data["reasoning_mode"] == "ultramath" and data["subagent_model"] == n
            assert "Request 2 members" in data["text"] and "ultramath_start" in data["text"]
        if route == "session_history":
            if len(pages) == 1 and start:
                assert data["after"] == 100
            offset = 1 if len(pages) > 1 else 101
            records = [dict(r, seq=i + offset) for i, r in enumerate(pages.pop(0))]
            return httpx.Response(200, json={"records": records, "next": 100 if pages else None})
        response = {
            "orgs": {"orgs": [{"name": "Costa Rica", "id": "t"}]},
            "model_catalog": {
                "models": [{"id": n, "reasoning": ["max"]}],
                "max_subagents": 4,
                "swarm_models": [n],
                "busy_swarm_models": [],
            },
            "project_create": {
                "private": True,
                "name": "p",
                "display_name": data.get("display_name"),
            },
            "chat_create": {"project": "p", "session": "c"},
            "chat_say": {"message_id": "id"},
        }[route]
        return httpx.Response(200, json=response)

    async def now(_):
        pass

    monkeypatch.setattr(native.asyncio, "sleep", now)
    kwargs = {
        "root": tmp_path,
        "key_loader": lambda _: "fake",
        "transport": httpx.MockTransport(respond),
    }
    assert asyncio.run(
        native.wave([native.question_packet(Q)], members=2, startup_seconds=300, **kwargs)
    ) == [expected]
    assert sent.count("chat_say") == 1 and "chat_stop" not in sent
    file = next(tmp_path.glob("native/*/0.json"))
    row = json.loads(file.read_bytes())
    trial = file.parent.name
    assert row["swarm_completed"] is start and row["reported_members"] == (2 if start else 0)
    assert row["answer"] == "A derivation"
    if start:
        assert row["observation_seconds"] == pytest.approx(
            780 + min(row["observed_start_seconds"], 300)
        )
    else:
        assert "observation_seconds" not in row
    assert expected in (file.parent / "index.md").read_text("utf8")
    if start:
        assert native.research_lead(trial, Q, n, tmp_path)["text"] == row["answer"]
        with pytest.raises(ProblemError):
            native.research_lead(trial, Q + " revised", n, tmp_path)
        with pytest.raises(ProblemError):
            native.research_lead(trial, Q, ROSTER["inkling"], tmp_path)
        row["records"][-3]["served_by"] = ROSTER["inkling"]
        save(file, row)
    with pytest.raises(ProblemError):
        native.research_lead(trial, Q, n, tmp_path)
    with pytest.raises(ProblemError):
        asyncio.run(native.wave([{"question": Q}], members=5, **kwargs))
    assert sent.count("project_create") == 1
