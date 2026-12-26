"""Explicit private Platform trials on frozen mathematical inputs."""

import asyncio
import json
import time
import uuid

import httpx

from .credentials import ProblemError, load_key
from .providers import OM, ROSTER
from .storage import HOME, digest, encode, safe_input, save

MODEL = ROSTER["deepseek"]


def summarize(records):
    calls, swarms, answer = [], [], ""
    starts = set()
    ended = set()
    terminal = False
    for r in records:
        kind = r["kind"]
        if kind == "model_call":
            calls.append(
                {
                    k: r.get(k)
                    for k in (
                        "served_by",
                        "reasoning_effort",
                        "input_tokens",
                        "output_tokens",
                        "finish_reason",
                    )
                }
            )
        if kind == "tool_call" and r.get("name") == "ultramath_start":
            starts.add(r["call_id"])
        if kind == "ultramath_ended":
            ended.add(r["swarm"])
            answer = ""
            terminal = False
        if kind == "tool_result" and r.get("call_id") in starts and not r.get("error_code"):
            try:
                details = json.loads(r["summary"])
                swarms.append(
                    {
                        k: details.get(k)
                        for k in ("swarm", "model", "members", "reasoning_effort", "minutes")
                    }
                )
            except (ValueError, TypeError, KeyError, AttributeError):
                pass
        if kind == "assistant" and r.get("text"):
            answer = r["text"]
            terminal = False
        if kind == "turn_complete":
            terminal = True
    # A coordinator can finish a turn just to announce that a swarm started.
    complete = (
        terminal
        and bool(answer.strip())
        and len(starts) == len(swarms)
        and all(s["swarm"] in ended for s in swarms)
        and bool(calls)
        and calls[-1]["finish_reason"] == "stop"
    )
    return {
        "coordinator_calls": calls,
        "reported_swarms": swarms,
        "answer": answer if complete else None,
    }


async def wave(
    packets,
    *,
    seconds=420,
    transport=None,
    key_loader=load_key,
    root=HOME,
    effort="max",
    trial=None,
):
    if not 1 <= len(packets) <= 4:
        raise ProblemError("Pilot admits one to four branches")
    path = root / "native" / (trial.hex[:16] if trial else uuid.uuid4().hex[:16])
    path.mkdir(parents=True)
    print("Native trial", path, flush=True)
    save(path / "inputs.json", safe_input(packets))
    async with httpx.AsyncClient(
        headers={"Authorization": "Bearer " + key_loader("platform")},
        trust_env=False,
        follow_redirects=False,
        timeout=20,
        transport=transport,
    ) as client:

        async def post(route, **data):
            try:
                response = await client.post(OM + "/" + route, json=data)
                if response.status_code != 200:
                    raise ProblemError(f"{route} HTTP {response.status_code}")
                return response.json()
            except (httpx.HTTPError, ValueError):
                raise ProblemError(f"{route} outcome unknown") from None

        orgs = await post("orgs")
        ids = {o["id"] for o in orgs["orgs"] if "Costa Rica" in (o["name"], o.get("display_name"))}
        if len(ids) != 1 or orgs.get("next"):
            raise ProblemError("Ambiguous team")
        team = ids.pop()
        catalog = await post("model_catalog")
        snapshot = {
            k: catalog[k] for k in ("models", "swarm_models", "busy_swarm_models", "max_subagents")
        }
        save(path / "catalog.json", snapshot)
        if (
            MODEL not in catalog["swarm_models"]
            or MODEL in catalog["busy_swarm_models"]
            or effort not in ("high", "max")
            or not any(m["id"] == MODEL and effort in m["reasoning"] for m in catalog["models"])
            or not catalog["max_subagents"]
        ):
            raise ProblemError("DeepSeek Ultramath unavailable")
        title = "melvyna-pilot-" + path.name
        project = await post("project_create", team=team, display_name=title, private=True)
        if project.get("private") is not True or project["display_name"] != title:
            raise ProblemError("Private project not confirmed")
        scope = {"team": team, "project": project["name"]}
        save(path / "project.json", scope)

        async def branch(i, packet):
            start = time.time()
            file = path / f"{i}.json"
            row = {
                "start": start,
                "input": digest(packet),
                "model": MODEL,
                "subagent_model": MODEL,
                "reasoning_mode": "ultramath",
                "reasoning_effort": effort,
                "records": [],
                "usage": None,
            }
            pending = False
            try:
                created = await post("chat_create", **scope, title=f"Branch {i}")
                session = dict(**scope, session=created["session"])
                row.update(session=session["session"], status="dispatching")
                save(file, row)
                pending = True
                ack = await post(
                    "chat_say",
                    **session,
                    model=MODEL,
                    subagent_model=MODEL,
                    reasoning_mode="ultramath",
                    reasoning_effort=effort,
                    text=encode(packet),
                )
                row.update(message_id=ack["message_id"], status="active")
                save(file, row)
                after = None
                while time.time() < start + seconds:
                    await asyncio.sleep(3)
                    page = await post("session_history", **session, after=after, limit=200)
                    for record in sorted(page["records"], key=lambda r: r["seq"]):
                        if after is None or record["seq"] > after:
                            if record["kind"].startswith("reasoning"):
                                record = {k: record[k] for k in ("kind", "at_ms", "seq")}
                            row["records"].append(record)
                            after = record["seq"]
                    row.update(summarize(row["records"]))
                    save(file, row)
                    if row["answer"] and not page.get("next"):
                        row["status"] = "coordinator_answer"
                        pending = False
                        break
            except (ProblemError, KeyError, TypeError) as exc:
                row["error"] = str(exc) if isinstance(exc, ProblemError) else "unexpected schema"
            finally:
                if pending:
                    row["status"] = "stop_unknown"
                    save(file, row)
                    try:
                        await post("chat_stop", **session, stop_ultramath=True)
                        row["status"] = "stop_requested"
                        tail = await post("session_history", **session, before=2**53 - 1, limit=50)
                        row["stop_events"] = [
                            r["kind"]
                            for r in tail["records"]
                            if r["kind"] in ("interrupted", "ultramath_ended")
                        ]
                    except (ProblemError, KeyError, TypeError) as exc:
                        row["stop_error"] = (
                            str(exc) if isinstance(exc, ProblemError) else "unexpected schema"
                        )
                row.setdefault("status", "blocked")
                row["elapsed"] = time.time() - start
                save(file, row)
            return row["status"]

        return await asyncio.gather(*(branch(i, p) for i, p in enumerate(packets)))
