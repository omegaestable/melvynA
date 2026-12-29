"""Autonomous campaigns, one accountable consultation per exchange."""

import json
import re
import time
from collections import Counter
from contextlib import closing

from . import council, erdos_agenda, erdos_brief, funding, packets, reconciliation, swarm, threads
from .credentials import ProblemError
from .providers import PROFESSOR, ROSTER, SOL
from .research_memory import SEED
from .solution import configure, focus, policy
from .storage import Journal, digest, save, write
from .theory import Theory, duplicate


def memory(state, graph, author, tid):
    return {
        "instructions": SEED["instructions"],
        **graph.packet(author),
        **threads.dossier(state, graph, tid, author),
    }


def final_attempt(cfg, item, task):
    """A visit limit prevents another council. The last open finding still merits a decision."""
    return bool(
        cfg.get("expert_protocol") == 2
        and task.get("reason") == "Attempt limit reached"
        and task.get("run") == item["id"]
        and task.get("mathematical_disposition") == "open"
        and item.get("disposition", {}).get("status") == "OPEN"
        and not item.get("coverage_errors")
        and not item.get("call_issues")
    )


def nominees(state):
    """One decision per finished journal, including councils inserted before an exchange."""
    cfg, runs = state["config"], state["runs"]
    if not cfg["gap"]:
        return
    if not cfg.get("expert_protocol"):
        if runs and runs[-1]["stage"] == "council" and not runs[-1].get("skip"):
            yield runs[-1]
        return
    for item in runs:
        if (
            item["stage"] != "council"
            or not item.get("done")
            or item.get("exchange")
            or item.get("skip")
        ):
            continue
        task = state.get("tasks", {}).get(item.get("assignment"))
        if (
            task
            and (task["work_state"] == "blocked" or task["mathematical_disposition"] != "open")
            and not final_attempt(cfg, item, task)
        ):
            item["skip"] = "Assignment blocked or retired since nomination"
            continue
        item.pop("nomination_wait", None)
        if cfg["flags"]:
            reason = state.get("paid_stop") or state.get("paid_unavailable")
            if any(
                r.get("uncertain") and r.get("assignment") == item.get("assignment") for r in runs
            ):
                reason = "Uncertain paid receipt on this branch requires reconciliation"
            if reason:
                item["nomination_wait"] = reason
                continue
        yield item


def prepare(path, state, models, graph):
    from .autonomous import exchange, next_council

    cfg, runs = state["config"], state["runs"]
    if cfg["gap"]:
        reconciliation.refresh(state)
    led = cfg.get("expert_protocol") == 2
    if cfg["gap"] and cfg.get("sol_supervision") and not led:
        from .supervision import due

        if plan := due(state, models):
            return plan, "supervision"
    for last in nominees(state):
        tid = last.get("assignment")
        with closing(Journal(last["id"], readonly=True)) as parent:
            parent.verify()
            if last.get("digest") and digest(parent.manifest) != last["digest"]:
                raise ProblemError("Council nomination manifest changed")
            order = ("inkling", "deepseek")
            if sum(r["stage"] == "exchange" for r in runs) % 2:
                order = order[::-1]
            for author in order:
                blocked = state.get("paid_stop") or state.get("paid_unavailable")
                if parent.manifest["jobs"][0].get("isolated"):
                    last["skip"] = "Independent branch remains isolated"
                    break
                mid = ROSTER[author]
                gap, notes = threads.candidate(parent, mid)
                if not notes:
                    continue
                focused = parent.manifest.get("math_protocol") == 2
                if focused and not gap:
                    last["skip"] = "Need a specific Kimi obstruction and a tested response"
                    continue
                if any(r.get("uncertain") and r.get("assignment") == tid for r in runs):
                    blocked = "Uncertain paid receipt on this branch requires reconciliation"
                prior = [
                    r["question"]
                    for r in runs
                    if r.get("question")
                    and (
                        r.get("professor_calls")
                        or (cfg.get("expert_protocol") and r.get("charges"))
                    )
                ]
                original = json.loads(cfg["gap"])
                if led:
                    # A duplicate first seat must not hide a different tested second seat.
                    proposed = erdos_agenda.obstruction(
                        parent, notes, exclude=[original["question"], *prior]
                    )
                    gap = proposed.get("question", "")
                changed = len(gap) >= 20 and not any(
                    duplicate(gap, q) for q in [original["question"], *prior]
                )
                repeat = bool(prior and not changed)
                if focused:
                    if not changed:
                        last["skip"] = "No distinct mathematical blocker"
                        continue
                    original.update(proposed if led else erdos_agenda.obstruction(parent, notes))
                if repeat and not (cfg.get("informed") and len(gap) >= 20):
                    last["skip"] = "No distinct narrower Kimi gap"
                    continue
                student_texts = [v["text"] for v in notes.values()]
                if any(
                    r.get("developments") and not threads.advances(student_texts, r["developments"])
                    for r in runs
                    if r.get("charges")
                ):
                    last["skip"] = "Student findings repeat an earlier paid dossier"
                    continue
                budget = funding.plan(cfg, runs, eligible=not repeat) if not blocked else None
                if repeat and not budget:
                    last["skip"] = blocked or "No distinct Kimi gap or spare Sol allocation"
                    continue
                if budget is None:
                    last["skip"] = blocked or "No funded exchange remaining"
                    if not tid or led:
                        break
                    # Kimi can still assess a specialist pair after the paid cap closes.
                    budget = {**cfg, "flags": []}
                if not focused and (changed or repeat):
                    original["independent_diagnosis"] += (
                        "\nOriginal obligation: "
                        + original["question"]
                        + "\nTest the proposed narrower implication. Decline escalation if routine, "
                        "unsupported, already settled or unrelated."
                    )
                    original["question"] = gap
                save(path / "gap.json", original)
                try:
                    m = exchange(models, path, {**budget, "author": author}, parent.id)
                except ProblemError as exc:
                    last["skip"] = str(exc)
                    continue
                configure(m)
                if focused:
                    m["math_protocol"] = 2
                if cfg.get("expert_protocol"):
                    m["expert_protocol"] = cfg["expert_protocol"]
                if led:
                    from .expert import configure_exchange

                    m["route"] = parent.manifest["obligation"]
                    try:
                        configure_exchange(m, cfg, parent, notes, models)
                    except ProblemError as exc:
                        last["skip"] = str(exc)
                        continue
                if state.get("evidence_protocol"):
                    from .frontier import PROMPT

                    m["evidence_protocol"] = 1
                    m["solution"]["repair"] += PROMPT
                m.update(
                    adaptive_context=True,
                    paid_windows=state.get("paid_windows", {}),
                    branch_consultation=changed,
                    assignment=tid,
                )
                m["limits"]["input"] = cfg["funding"].get("input_bytes", funding.PAID_INPUT)
                if cfg.get("closure_first"):
                    m["closure_first"] = 1
                    focus(m)
                if cfg.get("request_seconds"):
                    m["limits"]["until_stopped_request_seconds"] = cfg["request_seconds"]
                m["limits"]["parallel"] = min(2, cfg["parallel"])
                m["limits"]["calls"] += 7
                if m.get("sol"):
                    m["sol"]["reserve"] = cfg["funding"]["sol_cost"]
                job = m["jobs"][0]
                job["research_memory"] = memory(state, graph, mid, tid)
                if parent.manifest.get("joint_research"):
                    if not cfg.get("informed"):
                        job["research_memory"]["team_findings"] = packets.shared_cards(parent)
                    joint = state.get("synthesis", {})
                    if (
                        joint.get("source") == parent.id
                        and joint.get("unverified_native")
                        and joint.get("contributor") == mid == ROSTER["deepseek"]
                    ):
                        job["research_memory"]["unverified_synthesis"] = joint["unverified_native"]
                job["research_memory"]["student_developments"] = {
                    k: v["text"] for k, v in notes.items() if k not in m.get("tested_routes", {})
                }
                if cfg.get("informed"):
                    m["informed"] = True
                    research = job["research_memory"]
                    frozen = parent.manifest["jobs"][0]["research_memory"]
                    research["obligation"] = {
                        k: frozen["obligation"][k]
                        for k in ("id", "definitions", "acceptance", "source")
                    }
                    if "proof_packet" in frozen:
                        research["proof_packet"] = frozen["proof_packet"]
                        prior = research.get("previous_professor")
                        if (
                            prior
                            and digest(prior)
                            == frozen["proof_packet"]["candidate"]["source_sha256"]
                        ):
                            research["previous_professor"] = frozen["previous_professor"]
                    if "established" in frozen:
                        research["established"] = frozen["established"]
                    research["literature"] = frozen["literature"]
                    research["slab_controls"] = frozen["slab_controls"]
                    if focused:
                        research["mathematical_checks"] = frozen["mathematical_checks"]
                    if led:
                        for key in (
                            "unverified_sol_test",
                            "prior_attempt",
                            "sparse_hit_bound",
                            "latest_result",
                            "unverified_task_checks",
                        ):
                            if key in frozen:
                                research[key] = frozen[key]
                    if "unverified_parent" in frozen:
                        research["unverified_parent"] = frozen["unverified_parent"]
                if tid:
                    entry = next(
                        e
                        for e in graph.interventions()
                        if e["receipt"] == state["tasks"][tid]["thread"]
                    )
                    m["parent_claim"] = entry["claim"]
                    m["council_parent"]["task_list"] = {
                        "summary": entry["brief"]["summary"],
                        "tasks": [state["tasks"][tid]["task"]],
                    }
                if budget["flags"]:
                    last.pop("skip", None)
                return m, "exchange"
            last.setdefault("skip", "No usable Kimi and student evidence")
    if led and cfg["gap"] and cfg.get("sol_supervision"):
        from .supervision import due

        if plan := due(state, models):
            return plan, "supervision"
    m = next_council(models, state)
    if cfg.get("informed"):
        m["informed"] = True
        if "high" in models[ROSTER["kimi"]].supported_reasoning_efforts:
            m["postdoc_effort"] = "high"
    for job in m["jobs"]:
        job["isolated"] = False
    focused = cfg.get("math_protocol") == 2 and state.get("evidence_protocol") == 1
    if focused and cfg.get("expert_protocol"):
        m["expert_protocol"] = cfg["expert_protocol"]
    prioritize_tasks = erdos_agenda.plan(m) if focused else m["swarm"]["index"] % 4 in (1, 2)
    recent = runs[-1]["id"] if led and runs and runs[-1].get("success") else None
    if cfg.get("closure_first"):
        m["closure_first"] = 1
        prioritize_tasks = bool(
            m["swarm"]["index"] or not state.get("opening_evidence", {}).get("proof_packet")
        )
    if prioritize_tasks or recent:
        threads.assign(state, graph, m, preferred_run=recent)
    if not packets.freeze(m, state, graph):
        return None, "exhausted"
    m["joint_research"] = True
    m["lemma_review"] = True
    m["solution"] = policy()
    if m.get("closure_first"):
        focus(m)
    if state.get("evidence_protocol"):
        from .frontier import PROMPT
        from .scoped import INSTRUCTION

        m["solution"]["repair"] += PROMPT

        m["evidence_protocol"] = 1
        for key in ("author", "repair"):
            m["solution"][key] += INSTRUCTION
            if focused:
                m["solution"][key] += erdos_agenda.AUTHOR
                if m.get("expert_protocol"):
                    m["solution"][key] += (
                        "\nPartial notes must be plain text with BEST:, DERIVATION:, GAP:, TEST: "
                        "in that order, no article wrapper. Start TASK and DELTA on their own "
                        "lines. Define every variable and distribution in the reviewed claim "
                        "and derivation. The reviewers cannot see any packet or earlier draft."
                    )
        if focused:
            m["solution"]["breakthrough"] += (
                "\nAttack the prior GAP directly. Use a different argument each revision. "
                "Give an explicit bound or obstruction, and preserve the TASK scope."
            )
    m["policy"] = "Both teams share evidence. Rotate their common author family across cycles."
    for job in m["jobs"]:
        job["rotation"] = m["swarm"]["index"]
    m["swarm"]["diagnostics"] = False
    m["limits"]["calls"] = (
        sum(
            len(j["specialist_roles"])
            + 1
            + len(j.get("test_roles", ("postdoc_builder", "postdoc_tester")))
            for j in m["jobs"]
        )
        + 11
    )
    if led:
        from .expert import set_effort

        set_effort(m, models)
        m["policy"] = (
            "Independent Kimi attempts, a directed test of each and one common author. Fresh Kimi decides a tested blocker."
        )
    m["limits"].update(input=96000, integration_seconds=480, author_seconds=300, export_seconds=30)
    if cfg.get("request_seconds"):
        m["limits"]["until_stopped_request_seconds"] = cfg["request_seconds"]
    return m, "council"


async def lead(path, state, client, models, graph):
    """Run the standard opening before planning any council inference."""
    from .autonomous import deadline, persist
    from .campaign import RATES, Attempt, freeze, opening_request
    from .context import request_bytes
    from .scheduler import Scheduler, snapshot
    from .workflows import excerpt

    cfg = state["config"]
    runs = state["runs"]
    if not cfg.get("opening_usd") or (runs and runs[0].get("done")):
        return
    if not runs:
        if error := state.get("paid_unavailable"):
            raise ProblemError("Professor opening unavailable: " + error)
        plan = freeze(
            models,
            state["paid_windows"],
            {"erdos-200": council.ERDOS_200},
            0,
            cfg["usd"],
            2,
            RATES,
            agent_timeout=900,
            opening_timeout=1500,
            case_seconds=2460,
            opening_only=True,
        )["erdos-200"]
        if cfg.get("request_seconds"):
            plan["limits"]["until_stopped_request_seconds"] = cfg["request_seconds"]
        if cfg.get("informed"):
            research = erdos_brief.opening(graph, state["bibliography"])
            if cfg.get("math_protocol") == 2:
                research["test_to_extend"] = erdos_agenda.HIGH
                research["checks"] = erdos_agenda.GUARDS
                if cfg.get("expert_protocol"):
                    research["checks"] += " " + erdos_agenda.GROUPING
                if cfg.get("expert_protocol") == 2:
                    from .expert import opening_evidence

                    research = opening_evidence(research, state, plan["opening_input"])
            req = opening_request(council.ERDOS_200, research)
            if request_bytes(req) + 128 > plan["opening_input"]:
                # Drop only refresh metadata before touching mathematical evidence.
                research["bibliography"] = {
                    k: v for k, v in state["bibliography"].items() if k != "search"
                }
                research["search_omitted"] = (
                    "Opening byte ceiling. Full snapshot in research-memory.json."
                )
                req = opening_request(council.ERDOS_200, research)
            if cfg.get("expert_protocol") and request_bytes(req) + 128 > plan["opening_input"]:
                # An optional new countertest must never displace the original question.
                research["checks"] = erdos_agenda.GUARDS
                req = opening_request(council.ERDOS_200, research)
            if request_bytes(req) + 128 > plan["opening_input"]:
                raise ProblemError("Erdős opening exceeds the authorized input")
            plan.update(opening_research=research, opening_digest=digest(req))
            save(path / "opening-research.json", research)
        if not packets.admit(plan, deadline(state) - time.time()):
            raise ProblemError("Insufficient time for the Professor opening")
        with closing(Journal.create(plan)) as log:
            runs.append({"id": log.id, "stage": "opening", "digest": digest(plan)})
        persist(path, state)

    item = runs[0]
    with closing(Journal(item["id"])) as log:
        log.verify()
        if log.manifest["catalog"] != snapshot(models) or digest(log.manifest) != item["digest"]:
            raise ProblemError("Catalog or frozen opening changed")
        if not log.call("opening") and (error := state.get("paid_unavailable")):
            raise ProblemError("Professor opening unavailable: " + error)
        log.unbounded_time = state["deadline"] is None
        log.deadline = float("inf") if log.unbounded_time else min(log.deadline, deadline(state))
        attempt = Attempt(Scheduler(log, client), claim=lambda: False)
        print("Professor opening", log.id, flush=True)
        reviewed = await attempt.open()
        if not (row := log.call("opening")):
            raise ProblemError(
                "Professor opening did not dispatch: " + log.result("work/opening")["status"]
            )
        attempt.export(log.path / "report", "opening")
        item.update(threads.snapshot(state, log), done=True, summary="Opening " + row["status"])
        if reviewed:
            state["candidate"] = {
                "run": log.id,
                "job": "opening",
                "digest": digest(attempt.notes["opening"]),
                "reviewers": [r["family"] for r in log.result("reviews/opening") or []],
            }
            state["status"] = "Candidate ready for human verification"
        elif text := attempt.notes["opening"]:
            if cfg.get("informed") and attempt.best:
                _, body = attempt.best
                graph.add(
                    "candidate",
                    body.best,
                    gap=body.gap,
                    experiment=body.test,
                    derivation=body.manuscript,
                    model=PROFESSOR,
                    role="opening",
                    source=f"{log.id}/opening#{row['receipt']}",
                )
            if state.get("evidence_protocol"):
                from .frontier import GAP, packet

                body = attempt.best[1] if attempt.best else None
                state["opening_evidence"] = {
                    "run": log.id,
                    "receipt": row["receipt"],
                    "proof_packet": packet(
                        council.ERDOS_200,
                        body.manuscript if body else text,
                        body.gap if body and body.gap.lower() != "none" else GAP,
                        body.test if body else "Reconstruct the first unsupported implication",
                        source=digest(text),
                        objections=attempt.issues,
                        dependencies={k: v.model_dump() for k, v in body.obligations.items()}
                        if body
                        else {},
                    ),
                }
                save(path / "opening-proof.json", state["opening_evidence"])
            else:
                state["opening_evidence"] = {
                    "run": log.id,
                    "receipt": row["receipt"],
                    "unverified_excerpt": excerpt(text, 6500),
                    "review_findings": [excerpt(issue, 600) for issue in attempt.issues[:8]],
                    "instructions": "Reconstruct any step you use. Address objections before relying "
                    "on that step. Identify the opening contribution in your derivation or failure.",
                }
    persist(path, state)
    save(path / "progress.json", dashboard(state))


async def direct(path, state, client, models):
    from .autonomous import deadline, persist
    from .execution import run_log
    from .scheduler import snapshot

    cfg, runs = state["config"], state["runs"]
    b = cfg["funding"]
    if cfg.get("expert_protocol") == 2:
        # Validate the pinned postdoc before authorizing even the opening.
        if ROSTER["kimi"] not in models:
            raise ProblemError("The required Kimi postdoc is unavailable")
        models[ROSTER["kimi"]].options("high")

    async def discover():
        requested = [mid for mid, k in ((SOL, "sol"), (PROFESSOR, "professor")) if b[k]]
        try:
            if hasattr(client, "discover_paid"):
                state["paid_windows"] = await client.discover_paid(requested)
            elif SOL in requested:
                await client.discover_sol()
            state.pop("paid_unavailable", None)
        except ProblemError as exc:
            state["paid_unavailable"] = str(exc)
            state["next_discovery"] = time.time() + 300
            persist(path, state)

    if b:
        await discover()
    with closing(Theory(path)) as graph:
        if not state.get("seeded"):
            if not cfg.get("proof_pair"):
                graph.inherit()
            if cfg.get("expert_protocol") == 2:
                from .supervision import inherit_advice

                inherit_advice(path, state, graph if cfg.get("closure_first") else None)
            if cfg.get("informed"):
                state["prior_visits"] = graph.prior_visits(
                    manuscripts_only=bool(state.get("evidence_protocol"))
                )
            if cfg.get("informed") and "bibliography" not in state:
                state["bibliography"] = erdos_brief.bibliography(
                    focused=cfg.get("math_protocol") == 2
                )
            state["seeded"] = True
            threads.register(state, graph)
            persist(path, state)
        await lead(path, state, client, models, graph)
        while state["status"] == "running":
            if cfg.get("proof_pair") and runs and runs[-1].get("done"):
                state["status"] = "Bounded proof pair complete"
                break
            left = deadline(state) - time.time()
            if left <= 0 and (not runs or runs[-1].get("done")):
                state["status"] = "Deadline reached"
                break
            if runs and not runs[-1].get("done"):
                item = runs[-1]
                log = Journal(item["id"])
                if (
                    log.manifest["catalog"] != snapshot(models)
                    or digest(log.manifest) != item["digest"]
                ):
                    log.close()
                    raise ProblemError("Catalog or frozen plan changed")
            else:
                if b and state.get("paid_unavailable") and time.time() >= state["next_discovery"]:
                    await discover()
                m, stage = prepare(path, state, models, graph)
                if not m or not packets.admit(m, deadline(state) - time.time()):
                    state["status"] = (
                        "No fresh obligation" if not m else "Insufficient completion time"
                    )
                    break
                log = Journal.create(m)
                item = {
                    "id": log.id,
                    "stage": stage,
                    "digest": digest(m),
                    "assignment": m.get("assignment"),
                    "planned": bool(m.get("professor_waves")),
                }
                if stage == "exchange" and m.get("expert_protocol"):
                    source = m["council_parent"]["run"]
                    item["source_council"] = source
                    next(r for r in runs if r["id"] == source)["exchange"] = log.id
                if stage == "supervision":
                    item["councils"] = m["councils"]
                if m.get("math_mode"):
                    item.update(
                        priority=m["jobs"][0]["research_memory"]["obligation"]["acceptance"],
                        obligation=m["obligation"],
                        math_mode=m["math_mode"],
                    )
                    if m.get("advice_source"):
                        item["advice_source"] = m["advice_source"]
                runs.append(item)
                persist(path, state)
            log.unbounded_time = state["deadline"] is None
            log.deadline = (
                float("inf") if log.unbounded_time else min(log.deadline, deadline(state))
            )
            unavailable = (
                state.get("paid_unavailable") if log.manifest.get("allow_openai") else None
            )
            if unavailable or left <= 0 or any(r["status"] == "pending" for r in log.rows()):
                item["skip"] = (
                    unavailable or "Interrupted dispatch quarantined pending reconciliation"
                )
                log.close()
                for panel in runs[:-1]:
                    if not panel.get("done"):
                        with closing(Journal(panel["id"])) as interrupted:
                            panel.update(threads.snapshot(state, interrupted))
                            panel["contributions"] = graph.ingest(interrupted)
                            threads.account(state, panel, interrupted)
                            panel.update(
                                done=True, skip="Recovered interrupted background evidence"
                            )
            else:
                try:
                    if item["stage"] == "supervision":
                        from .supervision import run as supervise

                        with closing(log):
                            await supervise(log, client)
                    elif (
                        log.manifest.get("allow_openai")
                        and cfg["parallel"] >= 4
                        and cfg.get("expert_protocol") != 2
                    ):
                        from .overlap import run

                        await run(path, state, models, graph, client, log)
                    else:
                        await run_log(log, client)
                except ProblemError as exc:
                    item["skip"] = str(exc)
            with closing(Journal(item["id"])) as done:
                item.update(threads.snapshot(state, done))
                if item["stage"] == "exchange":
                    from .collaboration import field

                    notes = done.manifest["jobs"][0]["research_memory"]["student_developments"]
                    tested = done.manifest.get("tested_routes", {})
                    item["developments"] = [
                        field(v, "CLAIM") or v
                        for v in [
                            *notes.values(),
                            *(r["text"] for r in tested.values() if r["model"] != ROSTER["kimi"]),
                        ]
                    ]
                if item["stage"] == "supervision":
                    from .supervision import record

                    record(state, item, done)
                    item["contributions"] = 0
                else:
                    item["contributions"] = graph.ingest(done)
                threads.register(state, graph)
                threads.account(state, item, done)
                from .tasks import rebalance

                rebalance(state, graph)
                if (
                    state.get("evidence_protocol")
                    and item.get("assignment")
                    and state["tasks"][item["assignment"]]["work_state"] == "blocked"
                    and not final_attempt(cfg, item, state["tasks"][item["assignment"]])
                ):
                    item.setdefault(
                        "skip", "Assignment blocked. Revise or reconcile before escalation."
                    )
                swarm.observe(done, state)
                item["done"] = True
                item["summary"] = (
                    f"{len(done.rows())} requests, {item['contributions']} internal notes, USD {item['reserved']:.4f} reserved"
                )
                record_candidate(state, done)
                if item["stage"] == "council" and state["status"] == "running":
                    development = item["contributions"]
                    if cfg.get("expert_protocol") == 2:
                        # A stream of newly indexed notes can still be the same failed proof.
                        development = not item.get("coverage_errors") and item["math"][
                            "author_claim"
                        ] in ("proof", "refutation", "reduction", "complete_draft")
                    state["stale"] = 0 if development else state.get("stale", 0) + 1
                    if state["stale"] >= 5:
                        state["status"] = "Five councils without new developments"
                if (
                    not done.rows()
                    and len(runs) >= 3
                    and all(not r.get("models") for r in runs[-3:])
                ):
                    state["status"] = "No dispatchable providers"
            persist(path, state)
            if (
                cfg.get("ultramath_synthesis")
                and "synthesis" not in state
                and item["stage"] == "council"
                and state["status"] == "running"
                and item["contributions"]
                and deadline(state) - time.time() > 2850
                and done.manifest["pool"][done.manifest["swarm"]["index"] % 2] == ROSTER["deepseek"]
            ):
                from .synthesis import run as synthesize

                state["synthesis"] = {"source": item["id"], "status": "pending, do not retry"}
                persist(path, state)
                try:
                    state["synthesis"] = await synthesize(
                        item["id"],
                        True,
                        minutes=60 if state["deadline"] is None else 10,
                        until_done=state["deadline"] is None,
                    )
                except (ProblemError, OSError, ValueError, KeyError) as exc:
                    state["synthesis"]["status"] = "blocked or unknown: " + type(exc).__name__
                persist(path, state)
            save(path / "progress.json", dashboard(state))
            report(graph, path, state)
        persist(path, state)
        save(path / "progress.json", dashboard(state))
        report(graph, path, state)
    print(state["status"], path / "report.md")


def record_candidate(state, log):
    from .scoped import verified_full
    from .solution import eligible

    for job in log.manifest["jobs"]:
        result = log.result("result/" + job["id"]) or {}
        if job["problem"] != council.ERDOS_200:
            continue
        if log.manifest.get("solution"):
            if not eligible(result, job["problem"]):
                continue
            if log.manifest.get("evidence_protocol") == 1 and not verified_full(log, job, result):
                continue
        elif result.get("status") not in ("candidate_proof", "candidate_disproof"):
            continue
        state["candidate"] = {
            "run": log.id,
            "job": job["id"],
            "digest": digest(result["text"]),
            "reviewers": [r["family"] for r in result.get("review", [])],
        }
        state["status"] = "Candidate ready for human verification"
        return


def report(graph, path, state):
    summary = graph.summary()
    save(path / "theory.json", summary)
    frontier = graph.frontier()
    save(path / "frontier.json", frontier)
    save(path / "obligations.json", state.get("obligations", {}))
    if state["config"].get("informed"):
        save(
            path / "followups.json",
            {**graph.followups(ROSTER["inkling"]), **graph.followups(ROSTER["deepseek"])},
        )
    from .campaign_index import handoffs, headline

    save(path / "handoffs.json", list(handoffs(state)))

    lines = [
        "# Mathematical progress",
        council.ERDOS_200,
        *headline(state),
        "[Versioned claims, gaps, tests and scoped votes](handoffs.json)",
        "Model findings require independent verification. Novelty remains open.",
        "## Supported partial results",
    ]
    for r in summary["supported"]:
        lines.append(f"- {r['statement']} {r['hypotheses']} ({r['status']}, {r['source']})")
    if state["config"].get("informed"):
        lines.append("## Attempts and outstanding tests")
        lines.append(
            "[Visit history and unreturned seats](obligations.json) · [Proposed Kimi tests](followups.json)"
        )
        for key, item in state.get("obligations", {}).items():
            lines.append(f"- {key} · {item['visits']} visits · {item.get('acceptance', '')}")
            for branch in item.get("by_author", {}).values():
                for side, gap in branch.get("gaps", {}).items():
                    lines.append(f"  - {branch['run']} · {side} · {gap}")
    focused = state["config"].get("closure_first")
    if not focused:
        lines.append("## Next obligations")
        for r in frontier[:8]:
            lines.append(f"- {r['id']} · {r['statement']} — {r.get('gap', '')}")
    lines.append("## Professor follow-up")
    status = dashboard(state)
    if focused:
        lines.append(
            "[All assignments and evidence](progress.json) · [Other routes](frontier.json)"
        )
        lines.append(" · ".join(f"{n} {k}" for k, n in status["open_task_routing"].items()))
    for key, t in status["assignments"].items():
        if focused and t["queue"] != "active":
            continue
        lines.append(
            f"- {key} · {t['owner']} · {t['work_state']} · {t['review_state']} · "
            f"{t['mathematical_disposition']} · {t['scope']} · {t['reason']} · Next test — {t['next_test']}"
        )
    write(path / "mathematics.md", "\n\n".join(lines) + "\n")


def dashboard(state):
    runs = state["runs"]
    providers = {}
    for r in runs:
        for model, data in r.get("models", {}).items():
            providers.setdefault(model, Counter()).update(data)
    calls = sum(v["calls"] for v in providers.values())
    notes = sum(r.get("contributions", 0) for r in runs)
    reserved = sum(r.get("reserved", 0) for r in runs)
    last = max((r.get("last_success", 0) for r in runs), default=0)
    from .campaign_index import overview

    front = overview(state)
    tasks = front["assignments"]
    return {
        **front,
        "status": state["status"],
        "deadline": state["deadline"],
        "providers": providers,
        "funding": state["config"].get("funding"),
        "reserved_usd": reserved,
        "remaining_usd": state["config"]["usd"] - reserved,
        "known_billed_usd": sum(sum(r.get("confirmed", {}).values()) for r in runs)
        if any(r.get("confirmed") for r in runs)
        else None,
        "confirmed_charges": {r["id"]: r["confirmed"] for r in runs if r.get("confirmed")},
        "paid_stop": state.get("paid_stop"),
        "paid_unavailable": state.get("paid_unavailable"),
        "paid_windows": state.get("paid_windows", {}),
        "opening": next(
            (
                {
                    "run": r["id"],
                    "status": r.get("opening_status"),
                    "reserved_usd": r.get("reserved", 0),
                }
                for r in runs
                if r["stage"] == "opening"
            ),
            None,
        ),
        "full_candidate": state.get("candidate"),
        "worker_notes": notes,
        "total_calls": calls,
        "qualifying": sum(bool(r.get("qualified")) for r in runs),
        "planned": sum(bool(r.get("planned")) for r in runs),
        "dispatched": sum(r.get("professor_calls", 0) for r in runs),
        "completed": sum(r.get("completed", 0) for r in runs),
        "valid_interventions": sum(r.get("success", 0) for r in runs),
        "seconds_since_success": time.time() - last if last else None,
        "tasks_generated": len(tasks),
        "resolved": sum(
            t["mathematical_disposition"] == "resolved_for_scope" for t in tasks.values()
        ),
        "outstanding": sum(t["mathematical_disposition"] == "open" for t in tasks.values()),
        "task_status": front["task_funnel"]["mathematical_disposition"],
        "threads": state.get("threads", {}),
        "events": [
            {
                k: r[k]
                for k in (
                    "id",
                    "skip",
                    "errors",
                    "uncertain",
                    "handoff",
                    "context_bytes",
                    "question",
                )
                if r.get(k)
            }
            for r in runs
            if any(r.get(k) for k in ("skip", "errors", "handoff", "context_bytes"))
        ],
        "groups": state.get("groups", {}),
        "provider_windows": state.get("provider_windows", {}),
    }


def inspect_campaign(cid, command):
    from .autonomous import ROOT

    path = ROOT / cid
    if not re.fullmatch("[a-f0-9]{16}", cid) or not (path / "state.json").is_file():
        raise ProblemError("Unknown campaign")
    state = json.loads((path / "state.json").read_text(encoding="utf8"))
    if command in ("theory", "frontier"):
        if not (path / "theory.db").is_file():
            raise ProblemError("Historical campaign has no theory graph")
        with closing(Theory(path, readonly=True)) as graph:
            return graph.summary() if command == "theory" else graph.frontier()
    for r in state["runs"]:
        if "timing" not in r or not r.get("done"):
            with closing(Journal(r["id"], readonly=True)) as log:
                log.verify()
                if r.get("digest") and digest(log.manifest) != r["digest"]:
                    raise ProblemError("Campaign manifest mismatch")
                r.update(threads.snapshot(state, log))
                r["planned"] = bool(log.manifest.get("professor_waves"))
    reconciliation.refresh(state)
    return dashboard(state)
