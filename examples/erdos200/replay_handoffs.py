"""Offline reconstruction of four rejected minimum requests. No dispatch or journal writes."""

from contextlib import closing

from melvyna.context import request_bytes
from melvyna.domain import Blocker
from melvyna.endpoint_scan import controls
from melvyna.erdos_brief import bibliography, compact_for_paid
from melvyna.scheduler import Scheduler
from melvyna.storage import Journal


def replay(log):
    log.verify()
    s = Scheduler(log, None)
    m = log.manifest
    job = m["jobs"][0]
    memory = dict(job["research_memory"])
    memory.pop("team_findings")
    memory["literature"] = bibliography()
    with closing(Journal(m["council_parent"]["run"])) as source:
        source.verify()
        obligation = source.manifest["jobs"][0]["research_memory"]["obligation"]
        memory["slab_controls"] = controls(source.manifest["swarm"]["index"])
        memory["obligation"] = {
            k: obligation[k] for k in ("id", "definitions", "acceptance", "source")
        }
    results = log.results()
    slot, old = next(
        (k.removeprefix("context/"), v)
        for k, v in results.items()
        if k.startswith("context/") and not v["fits"]
    )
    keys = ["postdoc"]
    if slot == "consult":
        keys += ["sol/develop", "sol/strengthen", "postdoc/sol"]
    if slot == "research/sol/wave-1":
        keys = [
            "postdoc/sol",
            "professor-wave-1/reconstruct",
            "professor-wave-1/skeptic",
            "postdoc/students-1",
        ]
    notes = {"research/" + k: results["memory/research/" + k]["text"] for k in keys}
    base = {"original": job["problem"], "research_memory": memory}
    task = m["council_parent"].get("task_list")
    if slot == "consult":
        if task:
            base["assigned_obligation"] = task
        base.update(
            rounds=[],
            findings=notes,
            question=results["memory/research/postdoc/sol"]["gap"] or m["blocker"]["question"],
        )
        request = s.professor_request(Blocker.model_validate(m["blocker"]), 128000, base)
    else:
        assignment = "Prove or repair the missing implication identified by Kimi."
        if slot.endswith("wave-1"):
            task = dict(results["consultation/wave-1/tasks"])
            task.pop("output_cap")
            assignment = "Improve the latest Kimi argument using the two new student tests. Resolve the assignments."
        if task:
            base["task_list"] = task
        base.update(obstruction=m["blocker"], assignment=assignment, findings=notes)
        request = s.sol_request(base)
    if request_bytes(request) > old["limit_bytes"]:
        board = [v for k, v in results.items() if k.startswith("memory/")]
        base["research_memory"] = compact_for_paid(memory, [board, task])
        request = (
            s.sol_request(base)
            if slot != "consult"
            else s.professor_request(Blocker.model_validate(m["blocker"]), 128000, base)
        )
    return slot, old["request_bytes"], request_bytes(request), old["limit_bytes"]


if __name__ == "__main__":
    for rid in ("de8420f2b8504f59", "2f835ba0fac3466c", "c6274b2914b440cb", "f64dca1b1660499d"):
        with closing(Journal(rid)) as log:
            print(rid, *replay(log))
