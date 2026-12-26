import asyncio
import json
import os
import time
from contextlib import closing

import pytest
from test_core import blocker
from test_director import Team
from test_swarm import Agents

from melvyna import council, firstproof, full_replay
from melvyna.providers import Receipt
from melvyna.storage import HOME, Journal, digest, save


@pytest.mark.parametrize(
    ("complete", "paid"), [(True, True), (False, True), (True, False), (True, None)]
)
def test_full_replay(tmp_path, monkeypatch, roster, complete, paid):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(council, "extract", lambda _: ({"B3-prob-005": "placeholder"}, ""))
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    m = firstproof.plan(
        roster,
        {},
        "B1-prob-001",
        "An exact mathematical question for integration testing",
        0,
        legacy_joint=True,
    )
    full_replay.enable(m, {})

    async def wave(packets, **kw):
        if paid is None:
            raise OSError("offline fixture")
        assert all(packets[0]["claims"][k] for k in ("constructive", "adversarial"))
        save(
            HOME / "native" / kw["trial"].hex[:16] / "0.json",
            {"input": digest(packets[0]), "answer": "NATIVE LEMMA"},
        )
        return ["coordinator_answer"]

    monkeypatch.setattr(full_replay.native, "wave", wave)

    class Mixed(Team):
        async def generate(self, payload, **kw):
            if kw.get("postdoc") and payload["messages"][0]["content"] == full_replay.DIAGNOSE:
                return Receipt(
                    status="ok",
                    text=blocker().model_dump_json()
                    if paid is not None
                    else json.dumps({"derivation": "KIMI ARGUMENT"}),
                    actual=payload["model"],
                )
            reply = await super().generate(payload, **kw)
            if (
                paid is None
                and reply.text == "STATUS: PARTIAL\nrepaired"
                and json.loads(payload["messages"][-1]["content"])["manuscript"] == "invalid"
            ):
                return reply.model_copy(update={"text": "STATUS: PARTIAL\nintermediate"})
            if complete and reply.text == "STATUS: PARTIAL\nrepaired":
                return reply.model_copy(update={"text": "STATUS: PROOF\nrepaired"})
            return reply

    with closing(Journal.create(m)) as log:
        asyncio.run(firstproof.execute_case(log, Agents()))
        assert len(log.rows()) == 38
        assert not any(
            r["role"] in ("baseline", "author", "referee_a", "referee_b") for r in log.rows()
        )
        for row in log.rows():
            if row["role"] == "postdoc":
                packet = json.loads(log.get(row["request"])["messages"][-1]["content"])
                assert all(packet["attempts"][team] for team in ("constructive", "adversarial"))
        item = {}
        result = asyncio.run(
            full_replay.continuation(
                log,
                Mixed(),
                tmp_path / "case",
                item,
                time.time() + 2000,
                {"openai_cap_usd": 30 if paid else 1},
            )
        )
        assert (item["sol"], item["professor"]) == ((3, 1) if paid else (0, 0)), item
        assert result["independent"] == complete and len(result["reviews"]) == 2 * complete
        with closing(Journal(item["run"])) as child:
            assert sum(r["role"] == "author" for r in child.rows()) == 1
            reviews = [
                json.loads(child.get(r["request"])["messages"][-1]["content"])
                for r in child.rows()
                if r["role"].startswith("referee_")
            ]
            assert child.call("research/1/attack") and child.call("research/1/repair")
            if paid is None:
                assert child.call("research/2/attack") and child.call("research/2/repair")
            if complete:
                assert len(reviews) == 2 and reviews[0] == reviews[1]
                assert reviews[0]["manuscript"] == "repaired"
                assert "research_memory" not in reviews[0]
            else:
                assert reviews == []
            assert result["status"] == ("candidate_proof" if complete else "blank")
            assert ("code" in result) == complete
            assert len(list(tmp_path.rglob("blind/*.md"))) == int(complete)
            report = firstproof.export(child)
            assert (report.parent / "research.md").exists() == complete
            state = {"cases": {"B1-prob-001": {"done": True, "arms": {"collaborative": result}}}}
            firstproof.solution_report(tmp_path, state)
            summary = (tmp_path / "results.md").read_text(encoding="utf8")
            assert f"**{int(complete)} of 1**" in summary
            assert "partial" not in summary.lower()
            expected = "KIMI ARGUMENT" if paid is None else "NATIVE LEMMA"
            assert expected in str(child.get(child.call("research/author")["request"]))
            if paid:
                assert "Sol improvement" in str(child.get(child.call("consult")["request"]))
            assert item["reserved"] <= full_replay.RESERVE + 1e-9


@pytest.mark.skipif(os.getenv("FIRSTPROOF_REHEARSE") != "1", reason="requires pinned public inputs")
def test_joint_campaign(tmp_path, monkeypatch, roster):
    data, cases = firstproof.inputs()
    monkeypatch.chdir(tmp_path)
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    plans = {
        k: firstproof.plan(roster, data, k, q, i, legacy_joint=True)
        for i, (k, q) in enumerate(cases.items())
    }
    for m in plans.values():
        full_replay.enable(m, {})

    async def wave(packets, **kw):
        assert all(packets[0]["claims"].values())
        save(
            HOME / "native" / kw["trial"].hex[:16] / "0.json",
            {"input": digest(packets[0]), "answer": "NATIVE LEMMA"},
        )
        return ["coordinator_answer"]

    monkeypatch.setattr(full_replay.native, "wave", wave)

    class Joint(Team):
        async def generate(self, payload, **kw):
            if payload.get("messages"):
                system = payload["messages"][0]["content"]
                if system == full_replay.DIAGNOSE:
                    return Receipt(
                        status="ok", actual=payload["model"], text=blocker().model_dump_json()
                    )
                if (
                    "research_memory" in payload["messages"][-1]["content"]
                    and "NATIVE LEMMA" not in payload["messages"][-1]["content"]
                ):
                    return await Agents().generate(payload, **kw)
            return await super().generate(payload, **kw)

    state = {"deadline": time.time() + 25200, "cases": {k: {} for k in cases}}
    client = Joint()
    for _ in range(2):
        asyncio.run(firstproof.drive(tmp_path, state, plans, client))
    assert len(client.requests) == 30
    assert not list((tmp_path / "blind").glob("*.md"))
    grades = firstproof.evaluate(tmp_path, state, {})["collaborative"]
    assert grades["blanks"] == grades["denominator"] == 30
    for key, item in state["cases"].items():
        assert item["mixed"]["sol"] == 3
        assert item["arms"]["collaborative"]["reviews"] == []
        with closing(Journal(item["mixed"]["run"])) as child:
            child.verify()
            assert child.manifest["jobs"][0]["problem"] == cases[key]
