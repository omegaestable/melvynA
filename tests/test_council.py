import asyncio
import json
from collections import Counter

import pytest
from test_workflows import PASS

from melvyna.council import ERDOS_QUERY, SPECIALISTS, WAVES, assignments, plan, run
from melvyna.credentials import ProblemError
from melvyna.providers import COUNCIL, LEGACY_MUSE, REFEREE, ROSTER, Receipt
from melvyna.report import export
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal


def test_200_students(roster, dataset, tmp_path):
    from test_workflows import Script

    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    m = plan(roster, dataset, hyperfield=True, expanded=True)
    assert len({j["focus"] for j in m["jobs"]}) == 5
    log = Journal.create(m, tmp_path)
    try:
        asyncio.run(run(Scheduler(log, Script())))
        rows = log.rows()
        assert len(rows) == 230 and not log.remaining()
        assert sum(r["role"] == "postdoc" for r in rows) == 10
        assert sum(r["role"].startswith("referee") for r in rows) == 20
        for r in rows:
            packet = json.loads(log.get(r["request"])["messages"][-1]["content"])
            assert "prior_panel" not in str(packet)
            if r["role"] == "postdoc_builder":
                assert "postdoc" in packet["notes"] and "independent_check" in packet["notes"]
            if r["role"].startswith("referee"):
                assert set(packet) == {"original", "manuscript"}
        root = export(log).parent
        stages = json.loads((root / "summary.json").read_bytes())["stages"]
        assert stages["Students"]["complete"] == 200
    finally:
        log.close()


def test_balanced_expanded_council(roster):
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    expanded = plan(roster, erdos=True, expanded=True)
    assert expanded["students"] == 200 and expanded["limits"]["calls"] == 230
    assert {job["case"] for job in expanded["jobs"]} == {"erdos-200"}
    assert all(len(panel) == 23 for panel in assignments(expanded).values())
    manifest = plan(roster, erdos=True)
    seats = assignments(manifest)
    assert manifest["kind"] == COUNCIL and manifest["limits"]["calls"] == 200
    assert len(seats) == 10 and len({j["focus"] for j in manifest["jobs"]}) == 5
    assert len(set(sum(WAVES, ()))) == len(sum(WAVES, ())) == 16
    assert set(sum(WAVES, ())) == set(SPECIALISTS) - {"postdoc"}
    assert Counter(mid for panel in seats.values() for mid in panel.values()) == {
        ROSTER["deepseek"]: 90,
        ROSTER["inkling"]: 90,
        ROSTER[REFEREE]: 10,
        ROSTER["kimi"]: 10,
    }
    for panel in seats.values():
        assert len(panel) == 20
        assert len(set(panel.values())) == 4
        assert panel["postdoc"] == ROSTER["kimi"]
        assert {panel[r] for r in sum(WAVES, ())} == {panel["author"]}
        assert ROSTER[REFEREE] in (panel["referee_a"], panel["referee_b"])
    for role in ("referee_a", "referee_b"):
        assert sum(p[role] == ROSTER[REFEREE] for p in seats.values()) == 5
    for left, right in zip(manifest["jobs"][::2], manifest["jobs"][1::2]):
        assert left["problem"] == right["problem"] and left["focus"] == right["focus"]
        assert seats[left["id"]]["author"] != seats[right["id"]]["author"]
    # Discovery of the retired model cannot silently restore it as a fallback.
    roster[LEGACY_MUSE] = roster.pop(ROSTER[REFEREE]).model_copy(update={"id": LEGACY_MUSE})
    with pytest.raises(ProblemError, match="Missing council model"):
        plan(roster, erdos=True)


def test_erdos_literature_once_and_isolated(roster, tmp_path, monkeypatch):
    from melvyna import council

    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    manifest = plan(roster, erdos=True)
    manifest["jobs"] = manifest["jobs"][:2]
    seen = []

    def lookup(query):
        seen.append(query)
        return {"status": "unverified_leads", "leads": [{"title": "title sentinel"}]}

    class Worker:
        async def generate(self, payload, **kwargs):
            system = payload["messages"][0]["content"]
            if "VERDICT:" in system:
                return Receipt(status="ok", text=PASS)
            if "STATUS: PROOF" in system:
                return Receipt(status="ok", text="STATUS: PARTIAL\nA lemma")
            return Receipt(status="ok", text="Author note")

    monkeypatch.setattr(council, "literature_search", lookup)
    log = Journal.create(manifest, tmp_path)
    try:
        for _ in range(2):
            asyncio.run(run(Scheduler(log, Worker())))
        assert seen == [ERDOS_QUERY]
        assert len(log.rows()) == 40
        for row in log.rows():
            packet = log.get(row["request"])["messages"][-1]["content"]
            assert ("title sentinel" in packet) == (row["role"] == "literature")
            if row["role"].startswith("referee_"):
                assert set(json.loads(packet)) == {"original", "manuscript"}
                assert "Author note" not in packet
        for name in ("panel01", "panel02"):
            reviews = [
                log.get(log.call(f"{name}/referee_{role}")["request"]) for role in ("a", "b")
            ]
            assert reviews[0]["messages"][-1] == reviews[1]["messages"][-1]
            assert not log.result("result/" + name)["closed"]
        report = export(log)
        summary = json.loads((report.parent / "summary.json").read_bytes())
        assert summary["arxiv"]["count"] == 1
        assert sum(c["completed"] for c in summary["rotation"].values()) == 40
    finally:
        log.close()


def test_empty_author_keeps_leads_without_promotion(roster, dataset, tmp_path):
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    manifest = plan(roster, dataset)
    manifest["jobs"] = manifest["jobs"][:2]

    class Partial:
        async def generate(self, payload, **flags):
            system = payload["messages"][0]["content"]
            if "STATUS: PROOF" in system:
                return Receipt(status="incomplete", error="no_visible_answer")
            if "VERDICT:" in system:
                return Receipt(status="ok", text=PASS)
            return Receipt(
                status="incomplete",
                error="truncated",
                text="Useful partial calculation " + ("λ" * 5000),
            )

    log = Journal.create(manifest, tmp_path)
    try:
        asyncio.run(run(Scheduler(log, Partial())))
        result = log.result("result/panel01")
        assert result["status"] == "partial" and not result["closed"]
        assert "Useful partial calculation" in result["text"]
        assert "unfinished" in result["text"] and "excerpt" in result["text"]
        assert len(result["review"]) == 2
    finally:
        log.close()


def test_single_problem_council(roster, dataset):
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    manifest = plan(roster, dataset, hyperfield=True)
    jobs = manifest["jobs"]
    assert len(jobs) == 10 and manifest["limits"]["calls"] == 200
    assert {j["case"] for j in jobs} == {"B3-prob-005"}
    assert len({j["sha256"] for j in jobs}) == 1
    assert len({j["focus"] for j in jobs}) == 5
    assert all(
        left["focus"] == right["focus"] and left["rotation"] % 2 != right["rotation"] % 2
        for left, right in zip(jobs[::2], jobs[1::2])
    )
    assert not manifest["allow_openai"]


def test_one_wait_preserves_downstream_specialists(roster, dataset, tmp_path, monkeypatch):
    from types import SimpleNamespace

    from melvyna import scheduler

    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    m = plan(roster, dataset)
    m["jobs"] = m["jobs"][:2]
    clock = SimpleNamespace(now=1000)
    waits = []

    async def advance(delay):
        waits.append(delay)
        clock.now += delay

    monkeypatch.setattr(scheduler, "time", SimpleNamespace(time=lambda: clock.now))
    monkeypatch.setattr(scheduler.asyncio, "sleep", advance)

    class Recovering:
        async def generate(self, payload, **flags):
            if payload["model"] == ROSTER["deepseek"] and clock.now == 1000:
                return Receipt(status="unknown", error="unavailable_upstream", http_status=503)
            return Receipt(status="ok", text="A lemma")

    log = Journal.create(m, tmp_path)
    try:
        asyncio.run(run(Scheduler(log, Recovering())))
        assert waits == [60]
        assert log.result("cooldown/panel01")["wave"] == 1
        assert log.result("seat/panel01/skeptic")["status"] == "ok"
        assert log.result("seat/panel01/synthesizer")["status"] == "ok"
        assert log.call("panel01/analyst")["status"] == "unknown"
        assert len(log.rows()) <= 40
        asyncio.run(run(Scheduler(log, Recovering())))
        assert waits == [60]
    finally:
        log.close()


@pytest.mark.parametrize("available,recover", [(True, False), (False, False), (False, True)])
def test_rotation(roster, dataset, tmp_path, available, recover, monkeypatch):
    from types import SimpleNamespace

    from melvyna import scheduler

    clock = SimpleNamespace(now=1000)
    monkeypatch.setattr(scheduler, "time", SimpleNamespace(time=lambda: clock.now))
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    m = plan(roster, dataset)

    class Fake:
        active = peak = 0
        outages = iter((502, 503))

        async def generate(self, payload, *, professor=False, postdoc=False):
            assert not professor and postdoc == (payload["model"] == ROSTER["kimi"])
            self.active += 1
            self.peak = max(self.peak, self.active)
            await asyncio.sleep(0)
            self.active -= 1
            if recover and log.result("result/panel01") and log.result("result/panel02"):
                clock.now = 1100
            if payload["model"] == ROSTER["glm"] and not available and clock.now == 1000:
                code = next(self.outages)
                return Receipt(status="unknown", error=f"http_{code}", http_status=code)
            system = payload["messages"][0]["content"]
            text = (
                PASS
                if "VERDICT:" in system
                else "STATUS: PROOF\nExample"
                if "STATUS: PROOF" in system
                else "A lemma"
            )
            return Receipt(status="ok", actual=payload["model"], text=text)

    log = Journal.create(m, tmp_path)
    try:
        client = Fake()
        asyncio.run(run(Scheduler(log, client)))
        assert len(log.result("matched")) == 10
        slots = {r["slot"]: log.get(r["request"]) for r in log.rows()}

        def packet(slot):
            return json.loads(slots[slot]["messages"][-1]["content"])

        assert slots["panel01/analyst"]["max_tokens"] == 128000
        assert packet("panel01/skeptic")["notes"] == {"analyst": "A lemma", "strategist": "A lemma"}
        assert "skeptic" in packet("panel01/lemma_prover")["notes"]
        assert "prior_panel" in packet("panel05/skeptic")["notes"]
        assert "prior_panel" not in packet("panel03/skeptic")["notes"]
        assert set(packet("panel01/referee_a")) == {"original", "manuscript"}
        assert all(
            p[ROSTER["deepseek"]] == p[ROSTER["inkling"]] == "ok" for p in log.result("matched")
        )
        count = 200 if available or recover else 192
        assert len(log.rows()) == count and client.peak <= 7
        assert (
            sum(r["model"] == ROSTER["kimi"] and r["role"] == "postdoc" for r in log.rows()) == 10
        )
        assert len({r["role"] for r in log.rows()}) == 20
        assert all(
            log.result("result/" + j["id"])["closed"] == (available is True or (recover and i >= 2))
            for i, j in enumerate(m["jobs"])
        )
        if not available and not recover:
            assert sum(r["model"] == ROSTER["glm"] for r in log.rows()) == 2
        asyncio.run(run(Scheduler(log, client)))
        assert len(log.rows()) == count
        index = export(log)
        assert len(list(index.parent.glob("*-agents.md"))) == 10
        assert "Council overview" in index.read_text("utf8")
        summary = json.loads((index.parent / "summary.json").read_bytes())
        review = summary["rotation"][ROSTER[REFEREE]]
        assert review["http_502"] == review["http_503"] == int(not available)
        assert review["http_504"] == 0 and review["paused"] == 200 - count
    finally:
        log.close()


def test_followup_preserves_problem_and_varies_assignments(roster, tmp_path, monkeypatch):
    from types import SimpleNamespace

    from melvyna import council
    from melvyna.providers import PROFESSOR

    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    tasks = [
        {
            "id": str(i),
            "question": f"test bound {i}",
            "why_decisive": "uniformity",
            "expected_evidence": "derive",
        }
        for i in range(4)
    ]
    parent = SimpleNamespace(
        id="a" * 16,
        verify=lambda: None,
        manifest={
            "kind": "research",
            "mode": "live",
            "allow_openai": True,
            "jobs": [{"problem": council.ERDOS_200}],
        },
        result=lambda label: {"confirmed": True},
        call=lambda slot: {
            "model": PROFESSOR,
            "status": "ok",
            "role": "professor",
            "receipt": "receipt",
        },
        get=lambda key: {
            "actual": PROFESSOR,
            "text": json.dumps(
                {"tasks": tasks, "summary": "Estimate an error", "private": "discard"}
            ),
        },
    )
    brief = council.professor_brief(parent)
    assert "private" not in brief
    m = plan(roster, erdos=True, brief=brief)
    assert len({j["focus"] for j in m["jobs"]}) == 5
    assert all(j["problem"] == council.ERDOS_200 for j in m["jobs"])
    assert all(any(task["question"] in j["focus"] for j in m["jobs"]) for task in tasks)
    assert not m["allow_openai"]
    m["jobs"] = m["jobs"][:2]
    monkeypatch.setattr(council, "literature_search", lambda _: {"status": "empty", "leads": []})

    class Worker:
        async def generate(self, payload, **flags):
            return Receipt(status="ok", text="STATUS: PARTIAL\nA lemma")

    journal = Journal.create(m, tmp_path)
    try:
        asyncio.run(run(Scheduler(journal, Worker())))

        def messages(panel, role):
            return journal.get(journal.call(f"{panel}/{role}")["request"])["messages"]

        assert messages("panel01", "analyst") == messages("panel02", "analyst")
        assert messages("panel01", "skeptic")[0] != messages("panel02", "skeptic")[0]
        assert "test bound 0" in messages("panel01", "analyst")[-1]["content"]
        assert "test bound 0" not in messages("panel01", "referee_a")[-1]["content"]
        assert len(journal.rows()) == 40
        assert json.loads((export(journal).parent / "professor-tasks.json").read_bytes()) == brief
    finally:
        journal.close()
    response = {**parent.get("receipt"), "status": "ok"}
    original = parent.call("consult")
    parent.call = lambda slot: {**original, "status": "unknown", "request": "source"}
    records = {
        "diagnosis": {"confirmed": True},
        "professor-retry-reserved": {"request": "retry"},
        "professor-retry-result": {"receipt": response},
    }
    parent.result = records.get
    requests = {
        "source": {"input": "qualified"},
        "retry": {"input": "qualified", "reasoning": {"effort": "max"}, "model": PROFESSOR},
    }
    parent.get = requests.get
    assert council.professor_brief(parent)["tasks"] == tasks
    requests["retry"]["input"] = "changed"
    with pytest.raises(ProblemError, match="differs"):
        council.professor_brief(parent)
    requests["retry"]["input"] = "qualified"
    response["actual"] = "unbound"
    with pytest.raises(ProblemError, match="identity"):
        council.professor_brief(parent)
    with pytest.raises(ProblemError, match="erdos"):
        plan(roster, brief=brief)


def test_referee_rate_limit_does_not_pause_students(roster, tmp_path):
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    log = Journal.create(plan(roster, erdos=True, expanded=True), tmp_path)
    try:
        scheduler = Scheduler(log, object())
        referee = ROSTER["glm"]
        scheduler.observe(referee, {"error": "rate_limit", "retry_after": "5"}, 1000)
        assert scheduler.halt is None
        assert scheduler.retry_at[referee] == 1005
        assert scheduler.retry_at[ROSTER["deepseek"]] == 0
        scheduler.observe(referee, {"error": "quota"}, 1006)
        assert scheduler.halt == "quota"
    finally:
        log.close()
