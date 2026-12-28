"""Scoped campaign obligations. No transition here can change the root theorem."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .credentials import ProblemError
from .erdos_program import DEFERRED, ROUTING_V1, SECONDARY
from .storage import digest

CAPACITY = 4
ATTEMPTS = 2
AXES = ("work_state", "evidence_state", "review_state", "mathematical_disposition")
PROPOSAL = ("parent_gap", "implication", "necessity", "distinct_from")
# Only the signed Taylor test is equivalent. The tilt estimate is sufficient.
# The fingerprint includes both the originating receipt and the complete proposal.
SIGNED_TAYLOR = "aa77b718065de1cf7c2ca9f4e4c3c45c579ea4760c10e3818255703573f59a7b"


class Task(BaseModel):
    # Preserve team assignments, legacy assessments and evidence links on round trips.
    model_config = ConfigDict(extra="allow")
    thread: str
    task: dict
    owner: str = "Kimi"
    scope: str = Field(min_length=1)
    acceptance: str = Field(min_length=1)
    source_claim: str
    work_state: Literal["queued", "assigned", "attempted", "blocked", "complete"] = "queued"
    evidence_state: Literal["none", "partial", "candidate", "counterexample", "computation"] = (
        "none"
    )
    review_state: Literal["not_requested", "pending", "passed", "failed", "not_required"] = (
        "not_requested"
    )
    mathematical_disposition: Literal[
        "open", "resolved_for_scope", "refuted_for_scope", "stale", "duplicate"
    ] = "open"
    reason: str = Field(default="Awaiting assignment", max_length=320, min_length=1)
    next_test: str = Field(min_length=1)
    attempts: list[str] = []
    history: list[dict] = []
    run: str | None = None
    slots: list[str] = []
    artifact: str | None = None
    reviewer_families: list[str] = []
    acceptance_votes: list[str] = []
    queue: Literal["active", "backlog", "retired"] = "backlog"
    triage: str = ""
    order: int = 0
    attempt_base: int = 0

    @model_validator(mode="after")
    def consistent(self):
        if self.scope != self.task["question"] or self.acceptance != self.task["expected_evidence"]:
            raise ValueError("Task contract changed")
        if self.mathematical_disposition.endswith("_for_scope") and not (
            self.work_state == "complete"
            and self.review_state == "passed"
            and self.run
            and self.slots
            and self.artifact
            and len(set(self.reviewer_families)) == 2
            and self.acceptance_votes == [self.mathematical_disposition.split("_")[0].upper()] * 2
        ):
            raise ValueError("Missing scoped review evidence")
        return self

    def contract(self, tid):
        return {
            "id": tid,
            "scope": self.scope,
            "acceptance": self.acceptance,
            "source_claim": self.source_claim,
        }


def line(text):
    return " ".join(text.split())[:320]


def load(row, threads=None, order=0):
    """Project an old snapshot without treating a legacy status as reviewed evidence."""
    if "work_state" in row:
        return Task.model_validate(row)
    data = dict(row)
    old = data.pop("status", "open")
    t = data["task"]
    source = (threads or {}).get(data["thread"], {})
    retired = old in ("stale", "duplicate")
    claimed = old in ("resolved", "review required", "refutation reported")
    attempted = bool(data.get("attempts"))
    return Task(
        **data,
        scope=t["question"],
        acceptance=t["expected_evidence"],
        source_claim=source.get("claim", data["thread"]),
        order=order,
        legacy_status=old,
        mathematical_disposition=old if retired else "open",
        work_state="complete" if retired else "attempted" if attempted or claimed else "queued",
        queue="retired" if retired else "backlog",
        evidence_state="candidate"
        if claimed
        else "partial"
        if data.get("local_reviews")
        else "none",
        review_state="pending" if claimed else "not_requested",
        reason=line(
            f"Legacy {old}. Exact acceptance requires review." if claimed else f"Legacy {old}"
        ),
        next_test="Recheck scope and both review receipts" if claimed else t["expected_evidence"],
    )


def migrate(state):
    tasks = state.setdefault("tasks", {})
    for order, (tid, row) in enumerate(tasks.items()):
        if "work_state" not in row:
            tasks[tid] = load(row, state.get("threads"), order).model_dump()


def transition(task, event, reason, *, next_test=None, **evidence):
    """One validated change, with prior evidence and provenance retained."""
    data = task.model_dump()
    prior = {
        k: data[k]
        for k in (
            *AXES,
            "reason",
            "next_test",
            "run",
            "slots",
            "artifact",
            "reviewer_families",
            "acceptance_votes",
            "queue",
        )
    }
    if task.mathematical_disposition != "open" and event != "stale":
        raise ProblemError("Retired assignment needs a new statement")
    if event in ("stale", "duplicate"):
        data.update(work_state="complete", queue="retired", mathematical_disposition=event)
    elif event == "assign":
        if task.queue != "active" or task.work_state not in ("queued", "attempted"):
            raise ProblemError("Assignment unavailable")
        data.update(work_state="assigned")
    elif event == "retest":
        if not next_test or not line(next_test) or line(next_test) == line(task.next_test):
            raise ProblemError("A distinct concrete test is required")
        data.update(
            work_state="queued", queue="backlog", attempt_base=len(task.attempts), triage=""
        )
    elif event in ("blocked", "attempt", "assessment"):
        data.update(evidence)
        if event == "blocked":
            data.update(work_state="blocked", queue="backlog", triage="reconcile or revise")
        elif event == "attempt":
            data.update(work_state="attempted")
            if data["run"] not in data["attempts"]:
                data["attempts"].append(data["run"])
        elif task.work_state != "blocked":
            data.update(work_state="attempted")
    elif event in ("resolved_for_scope", "refuted_for_scope"):
        if (
            task.review_state != "passed"
            or not task.artifact
            or task.acceptance_votes != [event.split("_")[0].upper()] * 2
        ):
            raise ProblemError("No passing artifact for this scope")
        data.update(work_state="complete", mathematical_disposition=event, queue="retired")
    else:
        raise ProblemError("Unknown task transition")
    data.update(reason=line(reason), next_test=next_test or task.next_test)
    data["history"].append({"event": event, "before": prior})
    return Task.model_validate(data)


def register(state, graph):
    migrate(state)
    threads = state.setdefault("threads", {})
    tasks = state["tasks"]
    for entry in graph.interventions():
        key = entry["receipt"]
        if key in threads:
            continue
        run = next((r for r in state["runs"] if r["id"] == entry["run"]), {})
        threads[key] = {
            **{k: entry[k] for k in ("run", "slot", "claim", "author")},
            "parent": run.get("assignment"),
        }
        for proposal in entry["brief"].get("tasks", []):
            tid = digest([key, proposal["id"]])[:20]
            if tid in tasks:
                continue
            t = Task(
                thread=key,
                task=proposal,
                scope=proposal["question"],
                acceptance=proposal["expected_evidence"],
                next_test=proposal["expected_evidence"],
                source_claim=entry["claim"],
                order=len(tasks),
            )
            routing = proposal
            fingerprint = digest([key, proposal])
            focused = state.get("config", {}).get("math_protocol") == 2
            if state.get("config", {}).get("closure_first") and fingerprint == SIGNED_TAYLOR:
                routing = {**proposal, "necessity": "equivalent"}
                t.supervisor_routing = routing
            if (
                state.get("config", {}).get("task_routing") == 1
                and not any(k in proposal for k in PROPOSAL)
                and (
                    annotation := ROUTING_V1.get(fingerprint)
                    or (SECONDARY.get(fingerprint) if focused else None)
                )
            ):
                # Preserve the source task verbatim for identity and coverage checks.
                routing = annotation
                t.supervisor_routing = dict(annotation)
                if focused and fingerprint in SECONDARY:
                    t.secondary = True
                if state.get("config", {}).get("expert_protocol") and proposal["id"] in (
                    "audit-simultaneous-filter-cutoffs",
                    "rough-endpoint-counterfamily",
                    "slab-cover",
                    "positive-phase-B1",
                    "countertest-early-hit",
                    "signed-ranks",
                    "k2-counter",
                ):
                    t.triage = "deferred"

            def norm(v):
                return " ".join(v.split())

            for other_id, other in tasks.items():
                # Keep signs, symbols and variable case. Near matches require triage.
                same_id = (other["source_claim"], other["task"]["id"]) == (
                    t.source_claim,
                    proposal["id"],
                )
                same_statement = norm(other["scope"]) == norm(t.scope)
                if same_statement and norm(other["acceptance"]) == norm(t.acceptance):
                    t = transition(
                        t,
                        "duplicate",
                        f"Same statement and acceptance as {other_id}",
                        next_test=f"Follow {other_id}",
                    )
                    break
                if same_id or same_statement:
                    t.triage = "Conflicting source ID or acceptance test"
            if (
                state.get("evidence_protocol")
                and t.mathematical_disposition == "open"
                and (
                    not all(routing.get(k, "").strip() for k in PROPOSAL)
                    or routing.get("necessity") not in ("necessary", "sufficient", "equivalent")
                )
            ):
                t.triage = "Specify parent gap, implication, necessity and distinction"
            if t.triage:
                t.reason = t.triage
                t.next_test = "Triage proposal against current obligations"
                if t.triage == "deferred":
                    t.reason = "Supporting task. Reopen only for a concrete dependency of a principal route"
                    t.next_test = proposal["expected_evidence"]
                if focused and fingerprint in DEFERRED and t.mathematical_disposition == "open":
                    t.triage = "deferred"
                    t.reason = "Historical line deferred pending a specific mathematical dependency"
                    t.next_test = DEFERRED[fingerprint]
            tasks[tid] = t.model_dump()
    rebalance(state, graph)


def rebalance(state, graph):
    migrate(state)
    from .theory import INACTIVE

    tasks = state["tasks"]
    for tid, row in tasks.items():
        t = load(row)
        if t.mathematical_disposition in ("stale", "duplicate"):
            continue
        if graph.get(t.source_claim)["status"] in INACTIVE:
            t = transition(
                t, "stale", "Source claim inactive", next_test="Recheck the corrected premise"
            )
        elif t.mathematical_disposition == "open" and t.work_state not in ("assigned", "blocked"):
            prior = set(state.get("prior_visits", {}).get(tid, [])) if not t.attempt_base else set()
            if len(prior.union(t.attempts[t.attempt_base :])) >= ATTEMPTS:
                t = transition(
                    t,
                    "blocked",
                    "Attempt limit reached",
                    next_test="Revise the statement or supply a new test",
                )
        tasks[tid] = t.model_dump()
    focused = state.get("config", {}).get("closure_first")
    free = (1 if focused else CAPACITY) - sum(r["queue"] == "active" for r in tasks.values())
    waiting = sorted(
        (bool(r.get("secondary")), -r["order"] if focused else r["order"], key)
        for key, r in tasks.items()
        if r["queue"] == "backlog"
        and not r["triage"]
        and r["work_state"] in ("queued", "attempted")
    )
    for _, _, key in waiting[: max(0, free)]:
        tasks[key]["queue"] = "active"


def assign(state, graph, m, *, preferred_run=None):
    if m.get("assignment") or any(j.get("isolated") for j in m["jobs"]):
        return
    rebalance(state, graph)
    tasks = state["tasks"]
    busy = {r.get("assignment") for r in state["runs"] if not r.get("done")}

    def priority(key):
        row = tasks[key]
        parent = state["threads"][row["thread"]].get("parent")
        # Prefer untried prerequisites and tests that can eliminate a necessary condition.
        return (
            bool(preferred_run and state["threads"][row["thread"]]["run"] != preferred_run),
            len(row["attempts"]),
            bool(parent),
            row.get("supervisor_routing", row["task"]).get("necessity")
            not in ("necessary", "equivalent"),
            row["order"],
            key,
        )

    queue = [
        k
        for k, r in tasks.items()
        if r["queue"] == "active" and k not in busy and r["work_state"] in ("queued", "attempted")
    ]
    if not queue:
        return
    tid = min(queue, key=priority)
    t = transition(load(tasks[tid]), "assign", "Assigned to a matched pair")
    m["assignment"] = tid
    if state.get("evidence_protocol"):
        m["task_contracts"] = {tid: t.contract(tid)}
        parent = state["threads"][t.thread].get("parent")
        if parent in tasks and tasks[parent]["mathematical_disposition"] == "open":
            m["inherited_contracts"] = {parent: load(tasks[parent]).contract(parent)}
    tasks[tid] = t.model_dump()
    for job in m["jobs"]:
        tasks[tid].setdefault("teams", {})[job["team"]] = job["group"]
