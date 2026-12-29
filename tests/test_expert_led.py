import asyncio
import json
from contextlib import closing

import pytest
from test_collaboration import TASKS, Group
from test_evidence import state
from test_expert_protocol import ADVICE, BLOCKER
from test_informed import config
from test_workflows import GAP

from melvyna import council, director, expert, funding, supervision, threads
from melvyna.campaign_index import handoffs, journal_index
from melvyna.context import restore_input
from melvyna.credentials import ProblemError
from melvyna.erdos_brief import compact_for_paid, omit_uncited_search
from melvyna.providers import PROFESSOR, ROSTER, SOL, Receipt
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal, digest, encode, save
from melvyna.theory import Theory
from melvyna.workflows import execute


def settings(*options):
    return config(
        *options,
        "--expert-led",
        "--allow-openai",
        "--blocker",
        str(BLOCKER),
        "--price-ceiling",
        "16",
        "60",
        "--sol-price-ceiling",
        "4",
        "15",
        "--usd",
        "100",
        "--professor-waves",
        "7",
        "--sol-supervision",
    )


KIMI = """CLAIM: The diagonal contribution is controlled.
HYPOTHESES: Fix a positive step.
DERIVATION: Expand the centered product and remove complete periods.
FAILURE: Absolute values lose the entire endpoint term.
GAP: Can reflection bound the signed discrepancy of consecutive ranges on the actual interval?
TEST: Compare one missed endpoint with a pair of opposite signs."""
TEST = """CLAIM: Translating close frequencies can destroy the proposed bound.
HYPOTHESES: The intervals are short.
DERIVATION: Construct an aligned phase by translating the interval.
FAILURE: Restricting the location prevents free translation of the phases.
GAP: Can we localize the Fourier sum?
TEST: Calculate the centered sum without translating its endpoints."""


class Pair:
    def __init__(self, repeat=False):
        self.reviews = []
        self.repeat = repeat

    async def generate(self, req, **options):
        model = req["model"]
        system, user = [m["content"] for m in req["messages"]]
        packet = json.loads(user)
        if model == ROSTER["kimi"]:
            assert req["reasoning_effort"] == "high"
            assert not any(packet["attempts"].values())
            text = KIMI
        elif "STATUS: PROOF" in system:
            assert sum(map(len, packet["notes"].values())) == 4
            key = packet["research_memory"]["obligation"]["id"]
            change = "REPEAT" if self.repeat else "REDUCTION"
            text = (
                "STATUS: PARTIAL\nBEST: An aligned-phase obstruction.\nDERIVATION: "
                "Fix a frequency and translate to align at the chosen point.\n"
                f"TASK {key}: OPEN Need uniformity on the original intervals.\n"
                f"DELTA: {change} Joint estimate.\nGAP: A final survivor remains.\nTEST: Pair the signs."
            )
        elif "VERDICT:" in system:
            self.reviews.append(packet)
            text = GAP
        else:
            assert packet["notes"]["postdoc"].startswith(KIMI.split("GAP:")[0])
            text = TEST
        return Receipt(status="ok", actual=model, text=text)


def council_stage(path, data, roster, graph, repeat=False):
    for model in roster.values():
        model.supported_reasoning_efforts = ["low", "high"]
    m, stage = director.prepare(path, data, roster, graph)
    assert stage == "council" and m["limits"]["calls"] == 15
    pair = Pair(repeat)
    with closing(Journal.create(m)) as log:
        asyncio.run(council.run(Scheduler(log, pair)))
        log.verify()
        assert len(log.rows()) == (5 if repeat else 7)
        if not repeat:
            assert pair.reviews[0] == pair.reviews[1]
            assert set(pair.reviews[0]) == {"original", "manuscript"}
        item = {
            "id": log.id,
            "stage": stage,
            "done": True,
            "digest": digest(m),
            "obligation": m["obligation"],
            **threads.snapshot(data, log),
        }
        data["runs"].append(item)
        graph.ingest(log)
        threads.account(data, item, log)
        assert not item.get("coverage_errors")
        checkpoint = item["math_checkpoint"]
        assert checkpoint["test"] == "Pair the signs."
        assert checkpoint["gap"] == "A final survivor remains."
        assert not checkpoint["scoped_pass"]
        assert len(checkpoint["scoped_reviews"]) == (0 if repeat else 2)
        assert log.result("partial_route/" + m["jobs"][0]["id"] + "/1")
        return item


@pytest.mark.parametrize(
    "outcome", ["delivered", "continue", "overflow", "wrong_kimi", "unknown", "missing_coverage"]
)
def test_direct_route_and_receipts(tmp_path, monkeypatch, roster, outcome):
    monkeypatch.chdir(tmp_path)
    data = state()
    data["config"] = settings()
    with closing(Theory(tmp_path)) as graph:
        item = council_stage(tmp_path, data, roster, graph)
        assert not item.get("skip")
        if outcome == "overflow":
            data["paid_windows"] = {PROFESSOR: 128500}
        m, stage = director.prepare(tmp_path, data, roster, graph)
    assert stage == "exchange" and m["limits"]["usd"] == 11.16
    assert len(m["tested_routes"]) == 2 and m["professor_waves"] == 1

    class Client(Group):
        async def generate(self, req, **options):
            if options.get("postdoc"):
                assert req["reasoning_effort"] == "high"
                if outcome == "continue":
                    return Receipt(status="ok", actual=req["model"], text="CONTINUE\nA new proof.")
                if outcome == "wrong_kimi":
                    return Receipt(status="ok", actual=SOL, text="BLOCKED\n" + "X" * 50)
            if options.get("professor"):
                body = restore_input(req["input"])
                assert body["prior_waves"]["original"] == council.ERDOS_200
                assert KIMI in body["prior_waves"]["findings"].values()
                assert TEST in body["prior_waves"]["findings"].values()
                assert GAP not in req["input"]
            return await super().generate(req, **options)

    paid = Receipt(status="ok", actual=PROFESSOR, text=encode(TASKS))
    if outcome == "missing_coverage":
        m["council_parent"]["task_list"] = TASKS
    client = Client(
        [Receipt(status="unknown", error="timeout") if outcome == "unknown" else paid],
        integrate=outcome != "missing_coverage",
    )
    with closing(Journal.create(m)) as log:
        asyncio.run(execute(Scheduler(log, client)))
        log.verify()
        calls = log.rows()
        slots = [row["slot"] for row in calls]
        assert slots[0] == "research/postdoc"
        assert not set(slots) & {"research/strategy", "research/skeptic", "research/sol/develop"}
        summary = threads.snapshot(data, log)
        assert summary["qualified"] == (outcome in ("delivered", "unknown", "overflow"))
        if outcome == "delivered":
            assert slots[1] == "consult" and client.sol == 1
            assert log.call("research/sol/wave-1") and log.call("research/postdoc/wave-1")
            assert summary["success"] == 1 and summary["reserved"] == pytest.approx(11.16)
            assert not summary["escalation"]["first_stop"]
            changed = log.result("briefing/1")
            del changed["findings"]["research/postdoc"]
            with pytest.raises(ProblemError, match="Unverified hard-blocker"):
                expert.gate_receipt(log, changed)
            with closing(Theory(tmp_path)) as graph:
                assert expert.recover_proposal(graph, log) == log.call("consult")["receipt"]
                entry = next(e for e in graph.interventions() if e["run"] == log.id)
                checks = expert.task_checks(entry, TASKS["tasks"][0])
                assert [r["role"] for r in checks] == ["postdoc"]
                assert checks[0]["finding"]["reason"] == "the endpoint is uncontrolled"
                assert not expert.task_checks(entry, {"id": "unrelated"})
                assert "PIVOTAL DERIVATION" not in encode(checks)
            asyncio.run(execute(Scheduler(log, client)))
            assert log.rows() == calls
        elif outcome == "unknown":
            assert summary["uncertain"] == ["consult"] and client.sol == 0
            with closing(Theory(tmp_path)) as graph:
                assert not expert.recover_proposal(graph, log)
        else:
            assert not log.call("consult") and not summary["reserved"]
        if outcome == "wrong_kimi":
            assert summary["escalation"]["first_stop"]["status"] == "wrong_model"
        if outcome == "missing_coverage":
            assert "coverage" in summary["escalation"]["first_stop"]["decision"]
        if outcome == "overflow":
            assert slots == ["research/postdoc"]
            assert summary["escalation"]["first_stop"]["status"] == "over input limit"
            index = journal_index(log, stage)
            assert index["undelivered"][0]["slot"] == "consult"
            assert index["calls"][0]["effort"] == "high"
            assert log.get(log.result("packing/consult")["undelivered"])["blocker"] == m["blocker"]


def test_single_pair_sol_advice_reaches_next_route_and_fresh_campaign(
    tmp_path, monkeypatch, roster
):
    monkeypatch.chdir(tmp_path)
    data = state()
    data["config"] = settings()
    with closing(Theory(tmp_path)) as graph:
        item = council_stage(tmp_path, data, roster, graph, repeat=True)
        assert item["math"]["author_claim"] == "repeat"
        m, stage = director.prepare(tmp_path, data, roster, graph)
        assert stage == "supervision" and m["councils"] == [item["id"]]

        class Client:
            async def generate(self, req, **options):
                return Receipt(status="ok", actual=SOL, text=encode(ADVICE))

        with closing(Journal.create(m)) as log:
            asyncio.run(supervision.run(log, Client()))
            item = dict(
                id=log.id,
                stage=stage,
                done=True,
                digest=digest(m),
                councils=m["councils"],
                **threads.snapshot(data, log),
            )
            supervision.record(data, item, log)
            data["runs"].append(item)
            data["status"] = "paused"
            save(tmp_path / "old" / "state.json", data)
            fresh = {}
            supervision.inherit_advice(tmp_path / "new", fresh)
            assert fresh["sol_advice"] == data["sol_advice"]
        m, stage = director.prepare(tmp_path, data, roster, graph)
        assert stage == "council" and m["advice_source"] == item["id"]
        for job in m["jobs"]:
            assert job["research_memory"]["unverified_sol_test"]["strongest"] == ADVICE["strongest"]
        first = graph.attempt(ADVICE["priority"], ROSTER["deepseek"])
        assert first["argument"] == KIMI
        assert not graph.attempt(ADVICE["priority"], ROSTER["inkling"])
        assert not graph.attempt("independent-rigidity", ROSTER["deepseek"])


def test_expert_budget_and_pinned_modes():
    cfg = settings()
    with pytest.raises(ProblemError):
        config("--expert-led")
    assert not funding.plan(cfg, [], eligible=False)
    runs = [{"stage": "opening", "reserved": 8.192}]
    count = funding.supervision_batches(cfg, runs)
    assert count == 3
    for _ in range(count):
        runs.append({"stage": "supervision", "charges": {"sol": 3.528}, "reserved": 3.528})
    for _ in range(7):
        assert not funding.supervision_batches(cfg, runs)
        assert funding.plan(cfg, runs)
        runs.append(
            {
                "stage": "exchange",
                "charges": {"professor": 9.984, "sol": 1.176},
                "reserved": 11.16,
                "professor_calls": 1,
            }
        )
    assert not funding.plan(cfg, runs)
    assert sum(r["reserved"] for r in runs) < 100
    assert cfg["funding"]["input_bytes"] == 144000
    old = {
        **cfg,
        "funding": {
            **cfg["funding"],
            "professor_cost": 9.216,
            "sol_cost": 0.984,
            "input_bytes": 96000,
        },
    }
    saved = funding.plan(old, [])
    assert float(saved["flags"][2]) == 10.2
    assert saved["funding"]["input_bytes"] == 96000


def test_inline_open_redirects_once(tmp_path, monkeypatch, roster):
    from melvyna.collaboration import task_coverage
    from melvyna.scoped import partial_task_text

    class Inline(Pair):
        async def generate(self, req, **options):
            r = await super().generate(req, **options)
            r.text = r.text.replace(
                "DERIVATION: Fix a frequency and translate to align at the chosen point.\nTASK ",
                "DERIVATION: TASK ",
            ).replace(
                "DELTA:", "Fix a frequency and translate to align at the chosen point.\nDELTA:"
            )
            return r

    monkeypatch.chdir(tmp_path)
    data = {**state(), "config": settings()}
    for model in roster.values():
        model.supported_reasoning_efforts = ["low", "high"]
    with closing(Theory(tmp_path)) as graph:
        m, _ = director.prepare(tmp_path, data, roster, graph)
    with closing(Journal.create(m)) as log:
        asyncio.run(council.run(Scheduler(log, Inline())))
        name = m["jobs"][0]["id"]
        assert log.result(f"partial_route/{name}/1")["change"] == "reduction"
        assert not log.call(f"{name}/1/attack")
        text = log.result("result/" + name)["text"]
        tid = m["obligation"]
        tasks = [{"id": tid}]
        assert not task_coverage(tasks, text)
        assert task_coverage(tasks, partial_task_text(text))[tid]["status"] == "OPEN"
        assert not task_coverage(
            tasks, partial_task_text(text + f"\nTASK {tid}: RESOLVED all done")
        )


def test_cited_search_and_last_mathematical_attempt():
    search = {
        "unverified_metadata": [
            {"title": "Test on intervals", "url": "https://arxiv.org/abs/1234.12345v2"}
        ]
    }
    memory = {"literature": {"search": search, "scope_audit": "checked"}, "proof_packet": "keep"}
    for evidence in ["1234.12345", "Test on intervals", "literature.search"]:
        assert omit_uncited_search(memory, evidence) == memory
    assert omit_uncited_search(memory, "unrelated") == {
        "literature": {"scope_audit": "checked"},
        "proof_packet": "keep",
        "omitted_background_sha256": {"literature.search": digest(search)},
    }
    task = {
        "run": "test",
        "reason": "Attempt limit reached",
        "work_state": "blocked",
        "mathematical_disposition": "open",
    }
    item = {
        "id": "test",
        "stage": "council",
        "done": True,
        "assignment": "A",
        "disposition": {"status": "OPEN"},
    }
    data = {"tasks": {"A": task}, "runs": [item], "config": settings()}
    assert list(director.nominees(data)) == [item]
    item["coverage_errors"] = ["A"]
    assert not list(director.nominees(data))


def test_only_cited_revisions_follow_their_dependencies():
    slot = "panel01/2/repair"
    earlier = "panel01/postdoc_tester"
    notes = {slot: "Proof. USES: " + earlier, earlier: "Exact hypothesis."}
    memory = {"student_developments": notes}
    ordinary = "The author cannot repair this loss by applying Cauchy-Schwarz."
    result = compact_for_paid(memory, ordinary, clear_search=True)
    assert result == {"omitted_background_sha256": {k: digest(v) for k, v in notes.items()}}
    for citation in (slot, "USES: repair", "[repair]", "2/repair", "the repair argument"):
        assert compact_for_paid(memory, citation, clear_search=True) == memory
    assert compact_for_paid(memory, ordinary) == memory  # historical packing


def test_distinct_second_postdoc_can_be_nominated(tmp_path, monkeypatch, roster):
    monkeypatch.chdir(tmp_path)
    data = state()
    data["config"] = settings()
    first = KIMI.split("GAP: ")[1].splitlines()[0]
    second = (
        "Can one construct a monotone injection from all surviving starts into paired deficits?"
    )
    original = json.loads(data["config"]["gap"])
    data["config"]["gap"] = encode({**original, "question": first})
    old_generate = Pair.generate

    async def generate(self, req, **options):
        reply = await old_generate(self, req, **options)
        if reply.text == KIMI and getattr(self, "seen", False):
            reply.text = KIMI.replace(first, second)
        elif reply.text == KIMI:
            self.seen = True
        return reply

    monkeypatch.setattr(Pair, "generate", generate)
    with closing(Theory(tmp_path)) as graph:
        item = council_stage(tmp_path, data, roster, graph)
        assert list(handoffs(data)) == [item["math_checkpoint"]]
        m, stage = director.prepare(tmp_path, data, roster, graph)
    assert stage == "exchange" and m["blocker"]["question"] == second
    assert "panel02/postdoc_tester" in m["tested_routes"]
    with closing(Journal.create(m)) as log:
        expert.verify_routes(log)


def test_opening_preserves_current_math_and_sol_test_without_clipping():
    from melvyna.campaign import opening_request
    from melvyna.context import request_bytes
    from melvyna.erdos_agenda import SCREENED_GRID, SPARSE_TARGET

    research = {
        "bibliography": {"search": {"metadata": "x" * 2000}, "sources": ["checked"]},
        "recent_leads": "y" * 32000,
        "background": {"theory": "retained"},
    }
    data = {"sol_advice": {"cross-support-cancellation": ADVICE}}
    assert "latest_result" not in expert.opening_evidence(research, data, 32000)
    data["config"] = {"closure_first": 1}
    packed = expert.opening_evidence(research, data, 32000)
    assert packed["latest_result"] == SCREENED_GRID
    assert packed["test_to_extend"] == SPARSE_TARGET
    assert packed["unverified_sol_test"] == ADVICE
    assert packed["omitted_background_sha256"]["recent_leads"] == digest(research["recent_leads"])
    assert packed["search_omitted_sha256"] == digest(research["bibliography"]["search"])
    assert packed["bibliography"] == {"sources": ["checked"]}
    assert request_bytes(opening_request(council.ERDOS_200, packed)) + 128 <= 32000


def test_health_pipe_round_trips_mathematics(monkeypatch, capsys):
    from melvyna import cli

    data = {"handoff": "Erdős 200 · δ∑ ≤ ½ · ∀d"}
    monkeypatch.setattr(director, "inspect_campaign", lambda *_: data)
    asyncio.run(cli.dispatch(cli.parser().parse_args(["health", "0123456789abcdef"])))
    raw = capsys.readouterr().out
    assert raw.isascii() and json.loads(raw) == data


def test_pause_recovers_only_finished_math_for_the_matching_family(tmp_path, monkeypatch, roster):
    monkeypatch.chdir(tmp_path)
    data = state()
    data["config"] = settings()
    for model in roster.values():
        model.supported_reasoning_efforts = ["low", "high"]
    with closing(Theory(tmp_path)) as graph:
        m, _ = director.prepare(tmp_path, data, roster, graph)
        with closing(Journal.create(m)) as log:
            for job in m["jobs"]:
                packet = {"original": job["problem"], "research_memory": job["research_memory"]}
                req = {
                    "model": ROSTER["kimi"],
                    "messages": [
                        {"role": "system", "content": "Try a proof."},
                        {"role": "user", "content": encode(packet)},
                    ],
                }
                log.reserve(job["id"] + "/postdoc", "postdoc", req)
            log.finish(
                "panel01/postdoc",
                Receipt(status="ok", actual=ROSTER["kimi"], text=KIMI).model_dump(),
            )
            (note,) = threads.snapshot(data, log)["unfinished_attempts"]
            assert note["slot"] == "panel01/postdoc" and note["sha256"] == digest(KIMI)
            data["status"] = "paused"
            data["runs"] = [{"id": log.id, "digest": digest(m), "stage": "council"}]
            save(tmp_path / "old" / "state.json", data)
            fresh = state()
            fresh["config"] = settings()
            supervision.inherit_advice(tmp_path / "new", fresh)
            assert len(fresh["paused_attempts"]) == 1
            new, stage = director.prepare(tmp_path, fresh, roster, graph)
            memory = new["jobs"][0]["research_memory"]
            assert stage == "council" and memory["prior_attempt"]["argument"] == KIMI
            assert log.call("panel02/postdoc")["status"] == "pending"
            fresh["paused_attempts"][0]["author"] = ROSTER["inkling"]
            changed, _ = director.prepare(tmp_path, fresh, roster, graph)
            assert "prior_attempt" not in changed["jobs"][0]["research_memory"]
            log.verify()


def test_opening_to_exchange_to_next_pair(tmp_path, monkeypatch, roster):
    from test_campaign import answer
    from test_evidence import proposal

    from melvyna import autonomous, execution
    from melvyna.campaign_index import rebuild
    from melvyna.erdos_agenda import SPARSE_TARGET

    monkeypatch.chdir(tmp_path)
    for model in roster.values():
        model.context_window = 262144
        model.supported_reasoning_efforts = ["low", "high"]
    path = autonomous.ROOT / ("f9" * 8)
    path.mkdir(parents=True)
    data = state()
    data["config"] = settings("--professor-first", "--until-stopped")
    tasks = {**TASKS, "tasks": [{**proposal(), "id": "Q1"}]}
    opening = {**answer(council.ERDOS_200), "intent": "partial", "gap": "An endpoint remains."}

    class Client(Group):
        async def discover_paid(self, models):
            return dict.fromkeys(models)

        async def generate(self, req, **options):
            if options.get("professor") and not data["runs"][0].get("done"):
                research = json.loads(req["input"])["research_memory"]
                assert research["test_to_extend"] == list(SPARSE_TARGET)
                return Receipt(status="ok", actual=PROFESSOR, text=encode(opening))
            if req.get("messages") and "STATUS: PROOF" in req["messages"][0]["content"]:
                return Receipt(
                    status="ok",
                    actual=req["model"],
                    text="STATUS: PARTIAL\nBEST: A reduction.\nDERIVATION: Recheck the stated lower bound.\n"
                    "GAP: The endpoint is uncontrolled.\nTEST: Count one fiber.",
                )
            return await super().generate(req, **options)

    real_run = execution.run_log

    async def drive_child(log, client):
        if log.manifest.get("joint_research"):
            assert len(data["runs"]) == 2
            await real_run(log, Pair())
        else:
            await real_run(log, client)
            data["status"] = "paused"

    monkeypatch.setattr(execution, "run_log", drive_child)
    client = Client([Receipt(status="ok", actual=PROFESSOR, text=encode(tasks))])
    asyncio.run(director.direct(path, data, client, roster))
    assert [r["stage"] for r in data["runs"]] == ["opening", "council", "exchange"]
    summary = director.inspect_campaign(path.name, "health")
    assert (summary["astra_openings"], summary["astra_followups"]) == (1, 1)
    assert summary["reserved_usd"] == pytest.approx(8.192 + 11.16)
    assert summary["unverified_handoffs"][-1]["test"] == "Count one fiber."
    assert not summary["full_candidates"]
    with closing(Theory(path)) as graph:
        following, stage = director.prepare(path, data, roster, graph)
        assert stage == "council" and following["assignment"] in data["tasks"]
        for job in following["jobs"]:
            memory = job["research_memory"]
            assert memory["active_assignment"] == tasks["tasks"][0]
            assert memory["unverified_task_checks"][0]["task"] == "Q1"
    audit = rebuild(path.name)
    table = audit.read_text(encoding="utf8").split("| Start (s)")[1].split("\n\n")[0]
    assert len(table.splitlines()) == summary["returned_calls"] + 2
    assert (
        json.loads((audit.parent / "handoffs.json").read_bytes()) == summary["unverified_handoffs"]
    )
