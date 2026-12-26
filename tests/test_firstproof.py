import asyncio
import json
import os
import time
from contextlib import closing

import pytest
from test_swarm import Agents

from melvyna import firstproof as fp
from melvyna.storage import Journal, digest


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
