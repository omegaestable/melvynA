"""Evidence for direct, single-blocker exchanges in expert-led Erdős campaigns."""

from contextlib import closing

from .credentials import ProblemError
from .providers import ROSTER, SOL
from .scoped import blind_packet
from .storage import Journal, digest


def opening_evidence(research, state, limit):
    """Keep the current mathematical obstacle ahead of generic historical leads."""
    from . import council, erdos_agenda
    from .campaign import opening_request
    from .context import request_bytes

    data = {**research, "test_to_extend": erdos_agenda.SPARSE_TARGET}
    if state.get("config", {}).get("closure_first"):
        data["latest_result"] = erdos_agenda.SCREENED_GRID
    if advice := state.get("sol_advice"):
        data["unverified_sol_test"] = next(reversed(advice.values()))

    def fits():
        return request_bytes(opening_request(council.ERDOS_200, data)) + 128 <= limit

    if not fits() and "search" in data["bibliography"]:
        data["bibliography"] = dict(data["bibliography"])
        search = data["bibliography"].pop("search")
        data["search_omitted_sha256"] = digest(search)
    # The complete local record and the per-route Sol test survive in the parent.
    # Evict whole optional sections. Never slice a proposed argument mid-proof.
    for key in ("recent_leads", "background", "unverified_sol_test"):
        if fits():
            break
        if key in data:
            data.setdefault("omitted_background_sha256", {})[key] = digest(data.pop(key))
    return data


def set_effort(manifest, models):
    # Never inherit the inexpensive writer's effort at the mathematical gate.
    models[ROSTER["kimi"]].options("high")
    manifest["postdoc_effort"] = "high"


def tested_routes(parent, blocker, author):
    """Bind both failed attempts to the actual test of this particular Kimi proof."""
    from .council import assignments

    attempts = blocker["attempts"]
    roots = [key for key in attempts if key.endswith("/postdoc")]
    if len(roots) != 1 or len(attempts) != 2:
        raise ProblemError("Expected a Kimi proof and its independent test")
    root = roots[0]
    test = next(k for k in attempts if k != root)
    name = root.split("/")[0]
    seats = assignments(parent.manifest).get(name, {})
    if seats.get("author") != author or test not in (root + "_builder", root + "_tester"):
        raise ProblemError("Unmatched council routes")
    result = {}
    for slot, model in ((root, ROSTER["kimi"]), (test, author)):
        row = parent.call(slot)
        if not row or row["status"] != "ok" or row["role"] != slot.split("/")[1]:
            raise ProblemError("Missing tested council route")
        reply = parent.get(row["receipt"])
        packet = blind_packet(parent, row) or {}
        job = next(j for j in parent.manifest["jobs"] if j["id"] == name)
        if not (
            reply["actual"] == row["model"] == model
            and reply["text"].strip()
            and packet.get("original") == job["problem"]
            and packet.get("research_memory", {}).get("obligation")
            == job["research_memory"]["obligation"]
        ):
            raise ProblemError("Unverified mathematical route")
        if slot == test and packet.get("notes", {}).get("postdoc") != result[root]["text"]:
            raise ProblemError("The response did not test this Kimi derivation")
        result[slot] = {"receipt": row["receipt"], "text": reply["text"], "model": model}
    return result


def configure_exchange(m, cfg, parent, notes, models):
    set_effort(m, models)
    author = m["jobs"][0]["seats"]["author"]
    routes = tested_routes(parent, m["blocker"], author)
    test = next(k for k, v in routes.items() if v["model"] == author)
    if notes.get(test, {}).get("receipt") != routes[test]["receipt"]:
        raise ProblemError("Council evidence changed")
    m.update(tested_routes=routes, source_manifest=digest(parent.manifest), explain=False)
    if cost := cfg["funding"]["sol_cost"]:
        i = cfg["flags"].index("--sol-price-ceiling")
        m["sol"] = {
            "model": SOL,
            "rates": list(map(float, cfg["flags"][i + 1 : i + 3])),
            "reserve": cost,
            "effort": "xhigh",
            "calls": 1,
            "after_consultation": True,
        }


def verify_routes(log):
    """Reconstruct the nomination from immutable receipts before the paid boundary."""
    from .erdos_agenda import obstruction
    from .threads import candidate

    m = log.manifest
    source = m["council_parent"]["run"]
    author = m["jobs"][0]["seats"]["author"]
    with closing(Journal(source, log.path.parents[1], readonly=True)) as parent:
        parent.verify()
        _, notes = candidate(parent, author)
        facts = obstruction(parent, notes, question=m["blocker"]["question"])
        if not (
            parent.manifest.get("expert_protocol") == 2
            and digest(parent.manifest) == m["source_manifest"]
            and facts
            and all(m["blocker"].get(k) == v for k, v in facts.items())
            and tested_routes(parent, m["blocker"], author) == m["tested_routes"]
        ):
            raise ProblemError("The nominated obstruction or its evidence changed")


def gate_receipt(log, prior):
    """Check that this fresh postdoc actually saw both attempts and the blocker."""
    from .collaboration import task_coverage
    from .domain import Blocker
    from .providers import Receipt
    from .workflows import diagnosis

    m = log.manifest
    if m.get("direct_blocker"):
        job = m["jobs"][0]
        routes = {}
        for role in ("strategy", "skeptic"):
            slot = job["id"] + "/" + role
            route = log.call(slot)
            if not route or route["role"] != role or route["status"] != "ok":
                raise ProblemError("Missing independent blocker attempt")
            reply = log.get(route["receipt"])
            if not (
                route["model"] == reply.get("actual") == job["seats"]["author"]
                and blind_packet(log, route)
                == {"original": job["problem"], "obstruction": m["blocker"]}
                and reply.get("text", "").strip()
            ):
                raise ProblemError("Changed blocker attempt")
            routes[slot] = reply["text"]
        if len({text.strip() for text in routes.values()}) != 2 or m.get("professor_waves") != 1:
            raise ProblemError("Expected two distinct routes and one consultation")
    else:
        verify_routes(log)
        routes = {k: v["text"] for k, v in m["tested_routes"].items()}
    row = log.call("research/postdoc")
    if not row or row["role"] != "postdoc" or row["status"] != "ok":
        raise ProblemError("Missing postdoc decision")
    req = log.get(row["request"])
    packet = blind_packet(log, row) or {}
    ids = packet.get("note_ids", [])
    texts = packet.get("attempts", [])
    if len(set(ids)) != len(ids) or len(ids) != len(texts):
        raise ProblemError("Ambiguous note IDs in the postdoc request")
    attempts = dict(zip(ids, texts, strict=True))
    reply = Receipt.model_validate(log.get(row["receipt"]))
    finding = diagnosis(reply, True, Blocker.model_validate(m["blocker"]), ROSTER["kimi"])
    assigned = m.get("council_parent", {}).get("task_list")
    if assigned:
        tasks = assigned["tasks"]
        coverage = task_coverage(tasks, finding["opinion"])
        if not (
            packet.get("task_list") == assigned
            and len(coverage) == len(tasks)
            and coverage == log.result("inherited_task_coverage")
        ):
            raise ProblemError("Incomplete postdoc coverage of the assigned task")
    required = {**routes, "research/postdoc": reply.text}
    job = m["jobs"][0]
    if not (
        row["model"] == reply.actual == ROSTER["kimi"]
        and req.get("reasoning_effort") == "high"
        and packet.get("obstruction") == m["blocker"]
        and packet.get("original") == m["jobs"][0]["problem"]
        and all(attempts.get(k) == text for k, text in routes.items())
        and finding["confirmed"]
        and finding == log.result("diagnosis")
        and prior
        and prior == log.result("briefing/1")
        and prior.get("original") == job["problem"]
        and prior.get("question") == m["blocker"]["question"]
        and prior.get("assigned_obligation") == assigned
        and prior.get("research_memory", {}).get("proof_packet")
        == job.get("research_memory", {}).get("proof_packet")
        and all(prior.get("findings", {}).get(k) == text for k, text in required.items())
    ):
        raise ProblemError("Unverified hard-blocker decision")


def redirect_partial(log, job, result):
    """Send tested open mathematics to a fresh postdoc instead of rewriting it twice."""
    from .collaboration import task_coverage
    from .erdos_agenda import delta
    from .threads import candidate

    m = log.manifest
    if result["intent"] != "partial":
        return False
    if not m.get("joint_research"):
        from .solution import partial_fields

        # A successful exchange already included two mathematical tests and a
        # fresh Kimi attempt. Send the next test to the task queue immediately.
        integration = log.result("integration/1") or {}
        fields = partial_fields(result["text"])
        if (
            not fields
            or integration.get("origin") != "Professor"
            or not integration.get("coverage")
            or set(integration["coverage"]) != {t["id"] for t in integration["brief"]["tasks"]}
        ):
            return False
        log.checkpoint(
            f"partial_route/{job['id']}/{result['version']}",
            {
                "version": result["version"],
                "sha256": result["sha256"],
                "next": "test the assigned implication",
                "gap": fields["GAP"],
                "test": fields["TEST"],
                "automatic_approval": False,
            },
        )
        return True
    key = m["obligation"]
    text = result["text"]
    if m.get("closure_first"):
        from .scoped import partial_task_text

        text = partial_task_text(text)
    coverage = task_coverage([{"id": key}], text)
    change = delta(result, m["previous_proofs"])
    if coverage.get(key, {}).get("status") != "OPEN" or change in ("missing", "unclassified"):
        return False
    gap, _ = candidate(log, job["seats"]["author"])
    if not gap and change != "repeat":
        return False
    log.checkpoint(
        f"partial_route/{job['id']}/{result['version']}",
        {
            "version": result["version"],
            "sha256": result["sha256"],
            "change": change,
            "next": "different route" if change == "repeat" else "fresh blocker assessment",
            "gap": gap,
            "automatic_approval": False,
        },
    )
    return True


def task_checks(entry, task):
    """Pass only mathematical task findings across author rotations, never drafts or grades."""
    from .collaboration import field, task_coverage

    checks = []
    for row in entry["responses"]:
        if row["status"] != "ok" or row["role"] not in ("postdoc", "sol") or not row["text"]:
            continue
        coverage = task_coverage([task], row["text"])
        if task["id"] not in coverage:
            continue
        checks.append(
            {
                "source": row["receipt"],
                "role": row["role"],
                "task": task["id"],
                "finding": coverage[task["id"]],
                "test": field(row["text"], "TEST"),
                "gap": field(row["text"], "GAP"),
            }
        )
    return checks


def recover_proposal(graph, log):
    """Recover a delivered proposal from an interrupted exchange, never its authority."""
    from .domain import Blocker
    from .providers import PROFESSOR
    from .scheduler import Scheduler
    from .workflows import professor_task_list

    row = log.call("consult")
    m = log.manifest
    if not (
        m["kind"] == "research"
        and m.get("expert_protocol") == 2
        and row
        and row["role"] == "professor"
        and row["status"] == "ok"
        and row["model"] == PROFESSOR
        and (saved := log.result("consultation/wave-1/tasks"))
    ):
        return
    prior = log.result("briefing/1")
    gate_receipt(log, prior)
    req = log.get(row["request"])
    answer = log.get(row["receipt"])
    cap = m["professor_output_caps"][0]
    if not (
        answer.get("actual") == PROFESSOR
        and answer.get("status") == "ok"
        and req
        == Scheduler(log, None).professor_request(Blocker.model_validate(m["blocker"]), cap, prior)
        and saved == {"output_cap": cap, **professor_task_list(answer["text"])}
    ):
        raise ProblemError("Paused Professor evidence mismatch")
    graph.ingest(log)
    return row["receipt"]


def unfinished_attempts(log):
    """Recover independent, completed math before a joint draft exists. No nomination."""
    from . import council, packets
    from .providers import COUNCIL

    m = log.manifest
    if (
        m["kind"] != COUNCIL
        or not m.get("expert_protocol")
        or not m.get("obligation")
        or log.result("result/" + m["jobs"][0]["id"])
    ):
        return
    seats = council.assignments(m)
    for job in m["jobs"]:
        for suffix in ("postdoc_seed", "postdoc"):
            slot = job["id"] + "/" + suffix
            row = log.call(slot)
            if not row or row["status"] != "ok" or row["role"] != "postdoc":
                continue
            reply = log.get(row["receipt"])
            packet = blind_packet(log, row) or {}
            if not (
                row["model"] == reply["actual"] == ROSTER["kimi"]
                and packet.get("original") == job["problem"] == council.ERDOS_200
                and packet.get("research_memory", {}).get("obligation")
                == job["research_memory"]["obligation"]
            ):
                continue
            text = reply["text"]
            fields = packets.extract(text, log.id, slot, row["receipt"])["fields"]
            labels = [f["label"] for f in fields]
            if not all(labels.count(k) == 1 for k in ("DERIVATION", "FAILURE", "GAP", "TEST")):
                continue
            yield {
                "route": m["obligation"],
                "author": seats[job["id"]]["author"],
                "run": log.id,
                "slot": slot,
                "receipt": row["receipt"],
                "sha256": digest(text),
                "finished": row["finished"],
                **{f["label"].lower(): f["value"] for f in fields if f["label"] in ("GAP", "TEST")},
            }
