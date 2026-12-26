import argparse
import asyncio
import json
import os
import time
from contextlib import closing

import pytest
from test_swarm import Agents

from melvyna import firstproof as fp
from melvyna.storage import Journal, digest, save


def test_sample_is_frozen_on_resume(tmp_path, monkeypatch):
    cases = {f"B{b}-prob-{i:03}": f"Question {b}/{i}" for b in range(1, 4) for i in range(1, 11)}
    monkeypatch.setattr(fp, "ROOT", tmp_path)
    monkeypatch.setattr(fp, "inputs", lambda fetch: ({}, cases))
    monkeypatch.setattr(fp, "plan", lambda models, data, key, q, i: {"question": q, "index": i})
    seen = []

    async def discover(self):
        return {}

    async def drive(path, state, plans, client):
        save(path / "state.json", state)
        seen.append((path.name, state["sample"], list(plans)))

    monkeypatch.setattr(fp.Client, "discover", discover)
    monkeypatch.setattr(fp, "drive", drive)
    args = {
        "grades": None,
        "live": True,
        "resume": None,
        "sample_size": 10,
        "seed": 42,
        "fetch": False,
        "full": False,
        "allow_openai": False,
        "usd": 0,
    }
    asyncio.run(fp.main(argparse.Namespace(**args)))
    run, sample, ordering = seen[0]
    assert len(ordering) == len(set(ordering)) == 10
    assert list(fp.select_cases(dict(reversed(list(cases.items()))), 10, 42)) == ordering
    state = json.loads((tmp_path / run / "state.json").read_text(encoding="utf8"))
    assert state["sample"] == sample == {"seed": 42, "cases": ordering}
    args.update(resume=run, seed=None, sample_size=None)
    asyncio.run(fp.main(argparse.Namespace(**args)))
    assert seen == [(run, sample, ordering)] * 2


def test_sample_queues_follow_draw_order(tmp_path, monkeypatch):
    keys = [f"B2-prob-{i:03}" for i in (4, 8, 2, 1, 9, 3, 6, 5, 10, 7)]
    plans = {key: {"limits": {"seconds": 2460}, "case": key} for key in sorted(keys)}
    state = {
        "deadline": time.time() + 25200,
        "sample": {"seed": 42, "cases": keys},
        "cases": {key: {} for key in keys},
    }
    starts = []
    original_create = Journal.create

    def create(m):
        starts.append(m["case"])
        return original_create(m, tmp_path)

    async def execute_case(log, client):
        await asyncio.sleep(0)

    monkeypatch.setattr(Journal, "create", create)
    monkeypatch.setattr(fp, "execute_case", execute_case)
    monkeypatch.setattr(fp, "collect", lambda log, path, key: {"arms": {}})
    asyncio.run(fp.drive(tmp_path, state, plans, Agents()))
    assert starts == keys
    assert all(item["done"] for item in state["cases"].values())


def test_three_queues(tmp_path, monkeypatch, roster):
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    from melvyna import council

    monkeypatch.setattr(council, "extract", lambda _: ({"B3-prob-005": "placeholder"}, ""))
    monkeypatch.chdir(tmp_path)
    plans = {
        f"B{i}-prob-001": fp.plan(roster, {}, f"B{i}-prob-001", f"Unique problem {i}", i)
        for i in range(1, 4)
    }
    state = {"deadline": time.time() + 25200, "cases": {k: {} for k in plans}}
    client = Agents()
    asyncio.run(fp.drive(tmp_path, state, plans, client))
    for item in state["cases"].values():
        assert item["attempts"] == 48
        assert len(item["arms"]) == 4
        with closing(Journal(item["run"])) as log:
            for job in log.manifest["jobs"]:
                name = job["id"]
                assert item["arms"][name]["independent"]
                assert log.result("card/" + name + "/analyst")["receipt"]
                assert log.result("card/" + name + "/postdoc")["fields"]
                assert digest(job["research_memory"]) == log.manifest["corpus_sha256"]
                for r in log.rows():
                    assert "placeholder" not in str(log.get(r["request"]))
    assert len(list((tmp_path / "blind").glob("*.md"))) == 12
    asyncio.run(fp.drive(tmp_path, state, plans, client))
    assert sum(client.calls.values()) == 144
    template = json.loads((tmp_path / "blind" / "grading-template.json").read_text())
    assert all(r["missing"] == 3 for r in fp.evaluate(tmp_path, state, template).values())
    scores = {code: [{"C": 1, "E": 1, "A": 1}, {"C": 0, "E": 1, "A": 1}] for code in template}
    assert all(r["correct"] == 3 for r in fp.evaluate(tmp_path, state, scores).values())


@pytest.mark.skipif(os.getenv("FIRSTPROOF_REHEARSE") != "1", reason="requires pinned sources")
def test_all_statements(tmp_path, monkeypatch, roster):
    data, cases = fp.inputs()
    for model in roster.values():
        model.supported_reasoning_efforts = ["low"]
    plans = {k: fp.plan(roster, data, k, q, i) for i, (k, q) in enumerate(cases.items())}
    state = {"deadline": time.time() + 25200, "cases": {k: {} for k in plans}}
    monkeypatch.chdir(tmp_path)
    client = Agents()
    for _ in range(2):
        asyncio.run(fp.drive(tmp_path, state, plans, client))
    assert sum(client.calls.values()) == 1440
    for key, item in state["cases"].items():
        assert item["attempts"] == 48
        with closing(Journal(item["run"])) as log:
            log.verify()
            for job in log.manifest["jobs"]:
                assert item["arms"][job["id"]]["independent"]
            for row in log.rows():
                user = log.get(row["request"])["messages"][-1]["content"]
                assert (
                    user if row["role"] == "baseline" else json.loads(user)["original"]
                ) == cases[key]
    assert len(list((tmp_path / "blind").glob("*.md"))) == 120
