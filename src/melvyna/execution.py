"""Execute a prepared journal and close it even if export fails."""

from .providers import COUNCIL
from .report import export
from .scheduler import Scheduler
from .tooling import squares_examples
from .workflows import execute


async def run_log(log, client):
    print("Run", log.id, flush=True)
    try:
        if log.manifest["mode"] == "scripted":
            log.checkpoint("computation/grid", squares_examples())
        if log.manifest["kind"] == COUNCIL:
            from .council import run

            await run(Scheduler(log, client))
        else:
            await execute(Scheduler(log, client))
    finally:
        try:
            print(export(log))
        finally:
            log.close()
