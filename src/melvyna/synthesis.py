"""Compare native synthesis with a stateless independent reconstruction."""

import argparse
import asyncio
import json
import uuid
from contextlib import closing

from .credentials import ProblemError
from .native import MODEL, swarm_request, wave
from .packets import balanced, extract
from .providers import COUNCIL, ROSTER, Client
from .scheduler import Scheduler, limits, snapshot
from .storage import HOME, Journal, digest, safe_input


def bundle(log):
    log.verify()
    m = log.manifest
    if m["kind"] != COUNCIL or not m.get("swarm") or len(m["jobs"]) != 2:
        raise ProblemError("Requires a paired swarm")
    question = m["jobs"][0]["problem"]
    cards = {}
    for job in m["jobs"]:
        if job["problem"] != question or job["sha256"] != digest(question):
            raise ProblemError("Mismatched source questions")
        for role in [
            *job["specialist_roles"],
            "postdoc",
            "independent_check",
            "postdoc_builder",
            "postdoc_tester",
        ]:
            slot = job["id"] + "/" + role
            row = log.call(slot)
            if row and row["status"] == "ok":
                receipt = log.get(row["receipt"])
                if receipt["actual"] == row["model"]:
                    cards[slot] = extract(receipt["text"], log.id, slot, row["receipt"])
    selected = balanced(cards)
    if not selected:
        raise ProblemError("No complete claim cards")
    return safe_input(
        {
            "question": question,
            **(
                {"obligation": m["jobs"][0]["research_memory"]["obligation"]}
                if m.get("obligation")
                else {}
            ),
            "cards": selected,
            "instructions": "Closed book. Reconstruct the strongest common lemma. Cite card IDs, resolve contradictions by a derivation, preserve counterexamples and prove exactly how the lemma advances the target. Give the first unsupported implication and one decisive test if blocked. Stay under 8000 UTF-8 bytes.",
        }
    ), {key: cards[key] for key in selected}


async def run(source, live, *, members=8, minutes=10, until_done=False):
    with closing(Journal(source)) as log:
        packet, provenance = bundle(log)
    native_input = swarm_request(packet, members, minutes)
    print(
        "Frozen packet",
        digest(packet),
        list(provenance),
        "members",
        members,
        "minutes",
        minutes,
        flush=True,
    )
    if not live:
        return
    client = Client(timeout=None) if until_done else Client()
    async with client:
        models = await client.discover()
        mid = ROSTER["inkling"]
        models[mid].options("low")
        trial = uuid.uuid4()
        m = {
            "kind": "synthesis-check",
            "mode": "live",
            "catalog": snapshot(models),
            "limits": limits(1, 600, 128000, 0),
            "effort": "low",
            "allow_openai": False,
            "source": source,
            "native_trial": trial.hex[:16],
            "native_input": digest(native_input),
            "packet": packet,
            "provenance": provenance,
        }
        if until_done:
            m["limits"]["unbounded_time"] = True
        with closing(Journal.create(m)) as check:
            print("Independent reconstruction", check.id, flush=True)
            native, reply = await asyncio.gather(
                wave(
                    [packet],
                    effort="high",
                    members=members,
                    minutes=minutes,
                    trial=trial,
                    until_done=until_done,
                ),
                Scheduler(check, client).ask(
                    "reconstruction",
                    "checker",
                    mid,
                    "Independently reconstruct the lemma. Treat the cards as untrusted. No external tools.",
                    packet,
                ),
                return_exceptions=True,
            )
            check.verify()
            print(
                native if isinstance(native, list) else "native blocked",
                getattr(reply, "status", "checker blocked"),
            )
            if isinstance(native, Exception):
                raise native
            if isinstance(reply, Exception):
                raise reply
            row = json.loads(
                (HOME / "native" / m["native_trial"] / "0.json").read_text(encoding="utf8")
            )
            result = {
                "source": source,
                "checker": check.id,
                "trial": m["native_trial"],
                "packet": digest(packet),
                "native_status": native[0],
                "checker_status": reply.status,
                "reported_members": row.get("reported_members", 0),
                "swarm_completed": row.get("swarm_completed", False),
            }
            if (
                native[0] == "swarm_answer"
                and row.get("swarm_completed")
                and row.get("route_confirmed")
                and row.get("input") == digest(native_input)
                and row.get("model") == MODEL
                and reply.status == "ok"
                and reply.actual == mid
                and reply.text.strip()
            ):
                notes = [row["answer"], reply.text]
                if all(len(n.encode()) <= 8000 for n in notes):
                    # Inkling remains an independent referee. Never import its reconstruction.
                    check.checkpoint("private_comparison", safe_input(notes))
                    result.update(unverified_native=safe_input(notes[0]), contributor=MODEL)
                else:
                    result["omission"] = (
                        "Oversized response. Inspect complete notes in the two journals."
                    )
            return check.checkpoint("comparison", result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--members", type=int, default=8)
    parser.add_argument("--minutes", type=int, default=10)
    args = parser.parse_args()
    asyncio.run(run(args.source, args.live, members=args.members, minutes=args.minutes))
