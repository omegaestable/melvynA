"""Public First Proof replay. No grader inputs, retrieval, paid roles or repairs."""

import argparse
import asyncio
from contextlib import closing

from . import council, swarm
from .evaluation import source_files
from .execution import run_log
from .providers import Client
from .scheduler import Scheduler
from .storage import Journal, digest

PROMPT = "Solve the exact question closed book. Give a self-contained derivation or identify the exact gap. At most 1200 words."
ROUTES = (
    "Prove by compatible hyperaddition witnesses",
    "Disprove by constructing and checking a finite example",
    "Prove via exact reductions and distributivity",
    "Disprove by testing non-quotient constructions",
)


def native_inputs(question):
    return [
        {
            "question": question,
            "obligation": t,
            "instructions": "Closed book. No web, files, project history, or external tools. Use at most one background mathematical worker for this branch. Give a rigorous short derivation or explicit gap. Return CLAIM, USES, HYPOTHESES, DERIVATION, FAILURE, GAP, TEST on separate labelled lines.",
        }
        for t in ROUTES
    ]


def paired(models):
    m = council.plan(models, source_files(), hyperfield=True, expanded=True)
    swarm.configure(m, {"students": 40, "panels": 2, "parallel": 4}, 0, {})
    for j, direction in zip(m["jobs"], ("prove", "disprove"), strict=True):
        j.update(
            focus=f"Try to {direction} the original implication. Check all axioms and witness compatibility. Report a narrower result if blocked.",
            specialist_roles=["analyst", "strategist"],
            group="Hyperfield",
        )
    m.update(students=12, policy="Public replay, two matched roles per side, no external tools.")
    m["limits"].update(calls=18, seconds=2700, output=128000, draft_review_output=128000)
    return m


async def run(arm, live):
    async with Client() as client:
        m = paired(await client.discover())
        question = m["jobs"][0]["problem"]
        print(arm, digest(question), flush=True)
        if not live:
            return
        if arm == "native":
            from .native import wave

            print(await wave(native_inputs(question)))
        elif arm == "paired":
            await run_log(Journal.create(m), client)
        else:
            m.pop("swarm")
            m.update(
                kind="sample-control",
                prompt=PROMPT,
                policy="Sample one is the one-shot baseline. No best-of selection.",
            )
            m["limits"].update(calls=4, output=128000)
            with closing(Journal.create(m)) as log:
                print("Samples", log.id, flush=True)
                s = Scheduler(log, client)
                replies = await asyncio.gather(
                    *(
                        s.ask(f"sample/{i}", "baseline", mid, PROMPT, question)
                        for i, mid in enumerate(m["pool"][:2] * 2)
                    )
                )
                print([r.status for r in replies])
                log.verify()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("arm", choices=["samples", "paired", "native"])
    p.add_argument("--live", action="store_true")
    args = p.parse_args()
    asyncio.run(run(args.arm, args.live))
