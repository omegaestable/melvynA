"""Keep cheap panels working during long paid streams. No background OpenAI calls."""

import asyncio
import time
from contextlib import closing

from . import packets, swarm, threads
from .credentials import ProblemError
from .providers import REFEREE, ROSTER
from .storage import Journal, digest


async def during_exchange(path, state, models, graph, client, primary, *, poll=5):
    from .autonomous import deadline, persist
    from .director import prepare, record_candidate
    from .execution import run_log
    from .scheduler import snapshot

    runs = state["runs"]
    item = runs[-1]
    while True:
        if len(runs) > 1 and not runs[-2].get("done"):
            record = runs[-2]
            log = Journal(record["id"])
            if (
                log.manifest["catalog"] != snapshot(models)
                or digest(log.manifest) != record["digest"]
            ):
                log.close()
                raise ProblemError("Background panel manifest or catalog changed")
        else:
            if primary.done():
                return
            await asyncio.wait({primary}, timeout=poll)
            if primary.done() or state["status"] != "running":
                return
            with closing(Journal(item["id"])) as active:
                if not any(r["reserve"] and r["status"] == "pending" for r in active.rows()):
                    continue
            # The foreground scheduler owns at most two slots.
            cfg = {**state["config"], "parallel": state["config"]["parallel"] - 2, "gap": None}
            m, _ = prepare(path, {**state, "config": cfg}, models, graph)
            left = deadline(state) - time.time()
            if not m or not packets.admit(m, left):
                return
            log = Journal.create(m)
            record = {
                "id": log.id,
                "digest": digest(m),
                "stage": "council",
                "assignment": m.get("assignment"),
                "during": item["id"],
            }
            if m.get("math_mode"):
                record.update(
                    priority=m["jobs"][0]["research_memory"]["obligation"]["acceptance"],
                    obligation=m["obligation"],
                    math_mode=m["math_mode"],
                )
            runs.insert(-1, record)
            persist(path, state)
        log.unbounded_time = state["deadline"] is None
        log.deadline = float("inf") if log.unbounded_time else min(log.deadline, deadline(state))
        if any(r["status"] == "pending" for r in log.rows()):
            record["skip"] = "Interrupted background panel quarantined"
            log.close()
        else:
            try:
                await run_log(log, client)
            except ProblemError as exc:
                record["skip"] = str(exc)
        with closing(Journal(record["id"])) as done:
            record.update(threads.snapshot(state, done))
            record["contributions"] = graph.ingest(done)
            threads.account(state, record, done)
            swarm.observe(done, state)
            record["done"] = True
            record["summary"] = (
                f"Concurrent panel, {len(done.rows())} requests, {record['contributions']} internal notes"
            )
            record_candidate(state, done)
        persist(path, state)
        if len(runs) >= 4 and all(
            p.get("during") == item["id"] and not p["contributions"] for p in runs[-4:-1]
        ):
            return


class SharedLanes:
    def __init__(self, client):
        self.client = client
        self.wait_for_completion = getattr(client, "wait_for_completion", False)
        self.lanes = {ROSTER[REFEREE]: asyncio.Semaphore(1), ROSTER["kimi"]: asyncio.Semaphore(2)}

    async def generate(self, request, **options):
        if lane := self.lanes.get(request["model"]):
            async with lane:
                return await self.client.generate(request, **options)
        return await self.client.generate(request, **options)


async def run(path, state, models, graph, client, log):
    from .execution import run_log

    client = SharedLanes(client)
    primary = asyncio.create_task(run_log(log, client))
    try:
        await during_exchange(path, state, models, graph, client, primary)
    finally:
        await primary
