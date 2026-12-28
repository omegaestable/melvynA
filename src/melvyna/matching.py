"""Offline comparisons. No generation, native imports into solvers or model grading."""

import json
import re
from collections import Counter
from contextlib import closing
from statistics import mean

from . import campaign, firstproof, ladder, native
from .credentials import ProblemError
from .evaluation import grade
from .proof_packet import Candidate, parse_packet
from .providers import PROFESSOR, Model
from .solution import eligible
from .storage import HOME, Journal, digest, save, write

# First Proof Third Batch, Table 2. These rounded values never enter a worker packet.
HISTORICAL = {
    "source": "https://hexagonmath.org/pdf/2610.00244v1#page=26",
    "scope": "Published GPT-6 Astra and ProofCouncil with web search. Different conditions.",
    "GPT-6 Astra": [1, 0.33, 0.5, 1, 1, 1, 1, 0, 0.67, 0],
    "ProofCouncil": [1, 1, 1, 1, 1, 1, 0.67, 1, 0, 1],
}


def read(path):
    return json.loads(path.read_bytes())


def resources(log, calls):
    known = missing = 0
    errors = Counter()
    for call in calls:
        receipt = log.get(call["receipt"]) if call["receipt"] else {}
        if receipt.get("error"):
            errors[receipt["error"]] += 1
        usage = receipt.get("usage") or {}
        counts = [
            usage.get("input_tokens", usage.get("prompt_tokens")),
            usage.get("output_tokens", usage.get("completion_tokens")),
        ]
        known += sum(n for n in counts if type(n) is int)
        missing += int(any(type(n) is not int for n in counts))
    return {
        "attempts": len(calls),
        "statuses": dict(Counter(r["status"] for r in calls)),
        "errors": dict(errors),
        "known_tokens": known,
        "usage_missing": missing,
        "reserved_usd": round(sum(r["reserve"] for r in calls), 8),
        "billed_usd": None,
        "span_seconds": round(
            max(r["finished"] for r in calls) - min(r["started"] for r in calls), 2
        )
        if calls and all(r["finished"] for r in calls)
        else None,
    }


def ladder_rows(plan, run):
    with closing(Journal(run)) as log:
        log.verify()
        if log.manifest != plan:
            raise ProblemError("Run differs from the frozen screen")
        for job in plan["jobs"]:
            name = job["id"]
            res = log.result("result/" + name)
            if not res:
                raise ProblemError("Screen unfinished. Keep the original run.")
            status = res["status"]
            text = None
            if eligible(res, job["problem"]):
                text = res["text"]
            else:
                status = (
                    "blocked"
                    if res.get("interruption") or status in ("unreviewed", "blocked")
                    else "blank"
                )
            calls = [r for r in log.rows() if r["slot"].startswith(name + "/")]
            yield {
                "case": job["case"],
                "arm": job["arm"],
                "status": status,
                "text": text,
                "intent": res.get("intent"),
                "outcome": res["status"],
                "author": job["seats"]["author"],
                "interruption": res.get("interruption"),
                "resources": resources(log, calls),
            }


def campaign_rows(cases, run):
    path = HOME / "firstproof" / run
    state, plans = read(path / "state.json"), read(path / "plans.json")
    if (
        state.get("opening_protocol") != 1
        or state["plan_digest"] != digest(plans)
        or set(state["cases"]) != set(cases)
        or set(plans) != set(cases)
        or state["digest"] != digest([state.get("sample"), plans])
    ):
        raise ProblemError("Expected a frozen Professor-first Batch 3 parent")
    for case, question in cases.items():
        item, plan = state["cases"][case], plans[case]
        job = plan["jobs"][0]
        if (
            not item.get("done")
            or plan["order"] != list(cases)
            or job["id"] != case
            or job["problem"] != question
            or job["sha256"] != digest(question)
            or plan.get("opening_protocol") != 1
            or plan["mode"] != "live"
        ):
            raise ProblemError("Incomplete or mismatched Batch 3 campaign")
        final = item["arms"]["collaborative"]
        if not item.get("run"):
            if final["status"] != "blocked":
                raise ProblemError("Missing campaign journal")
            for arm in ("astra_opening", "campaign"):
                yield {"case": case, "arm": arm, "status": "blocked", "reason": "no dispatch"}
            continue
        with closing(Journal(item["run"])) as log:
            log.verify()
            if log.manifest != plan or not log.result("campaign/evidence"):
                raise ProblemError("Campaign journal does not match completed case")
            opening = log.call("opening")
            row = {
                "case": case,
                "arm": "astra_opening",
                "status": "blocked",
                "resources": resources(log, [opening] if opening else []),
            }
            if opening:
                req = log.get(opening["request"])
                if (
                    opening["role"] != "opening"
                    or req != campaign.opening_request(question)
                    or digest(req) != plan["opening_digest"]
                ):
                    raise ProblemError("Unexpected one-shot input")
                row["outcome"] = opening["status"]
                if opening["status"] == "ok":
                    receipt = log.get(opening["receipt"])
                    if receipt["actual"] != PROFESSOR or not receipt["text"].strip():
                        raise ProblemError("Unverified opening receipt")
                    # Include rejected full claims. Review votes must not select baseline papers.
                    row.update(status="one_shot", text=receipt["text"])
                    try:
                        candidate = parse_packet(Candidate, receipt["text"])
                    except ValueError:
                        row["outcome"] = "unstructured"
                    else:
                        row.update(text=candidate.manuscript, intent=candidate.intent)
                        if candidate.intent == "partial":
                            row["status"] = "partial"
            yield row
            row = {
                "case": case,
                "arm": "campaign",
                "status": final["status"],
                "resources": resources(log, log.rows()),
            }
            reviewed = log.result("reviewed")
            if reviewed:
                slot = reviewed["slot"]
                check = campaign.recheck(log, slot)
                text = log.get(log.call(slot)["receipt"])["text"]
                candidate = parse_packet(Candidate, text)
                if (
                    not check["passes_current_gate"]
                    or digest(text) != reviewed["sha256"]
                    or final.get("sha256") != digest(text)
                    or final["status"] != "candidate_" + candidate.intent
                ):
                    raise ProblemError("Final paper differs from reviewed candidate")
                row.update(text=candidate.manuscript, intent=candidate.intent, stage=slot)
            elif final["status"] not in ("blocked", "blank") or final.get("code"):
                raise ProblemError("Unverified campaign submission")
            yield row


def native_rows(cases, trials, members, minutes, startup_seconds=0):
    native.startup_allowance(startup_seconds)
    expected = {
        digest([native.swarm_request(native.question_packet(q), members, minutes)]): k
        for k, q in cases.items()
    }
    seen = set()
    for trial in trials:
        if not re.fullmatch("[a-f0-9]{16}", trial):
            raise ProblemError("Invalid native trial ID")
        path = HOME / "native" / trial
        if (path / "intent.json").is_file() and read(path / "intent.json").get(
            "startup_seconds", 0
        ) != startup_seconds:
            raise ProblemError("Native observation budget differs from the comparison")
        case = expected.get(digest(read(path / "inputs.json")))
        if not case or case in seen:
            raise ProblemError("Duplicate or unmatched native trial, question or settings")
        seen.add(case)
        branch = read(path / "0.json") if (path / "0.json").is_file() else {}
        status = branch.get("status", "no_branch_record")
        blocked = read(path / "blocked.json") if (path / "blocked.json").is_file() else {}
        records = branch.get("records", [])
        observed = native.summarize(records)
        starts = {
            c["call_id"]
            for c in records
            if c["kind"] == "tool_call" and c.get("name") == "ultramath_start"
        }
        started = next(
            (
                r.get("at_ms")
                for r in records
                if r["kind"] == "tool_result"
                and r.get("call_id") in starts
                and not r.get("error_code")
            ),
            None,
        )
        delay = branch.get("observed_start_seconds")
        if (
            delay is None
            and started is not None
            and branch.get("start")
            and observed["reported_swarms"]
        ):
            delay = round(started / 1000 - branch["start"], 2)
        row = {
            "case": case,
            "arm": "ultramath",
            "trial": trial,
            "status": "blocked",
            "outcome": status,
            "refusal": blocked or None,
            "resources": {
                "elapsed_seconds": branch.get("elapsed"),
                "observed_start_seconds": delay,
                "total_tokens": None,
                "reported_members": observed["reported_members"],
                "coordinator_calls": len(observed["coordinator_calls"]),
            },
        }
        if status == "swarm_answer":
            lead = native.research_lead(trial, cases[case], native.MODEL)
            if (
                branch.get("reasoning_mode") != "ultramath"
                or branch.get("reasoning_effort") != "max"
            ):
                raise ProblemError("Unexpected native routing")
            text = lead["text"]
            # Remove just the labelled participation paragraph, never its trailing conclusions.
            disclosure = re.search(
                r"(?m)^## Swarm report\r?\n\r?\nThe swarm finished with [^\r\n]+(?:\r?\n\r?\n|\Z)",
                text,
            )
            if disclosure and text[: disclosure.start()].strip():
                row["omitted_disclosure"] = {
                    "sha256": digest(disclosure[0]),
                    "span": disclosure.span(),
                }
                text = text[: disclosure.start()] + text[disclosure.end() :]
            if not text.strip():
                raise ProblemError("Missing native manuscript after blinding")
            row.update(status="native_answer", text=text, receipt=lead["receipt"])
        yield row


def paired(cases, scores, left, right):
    a, b = (scores[arm]["cases"] for arm in (left, right))
    differences = {k: a[k]["C"] - b[k]["C"] for k in cases if k in a and k in b}
    return {
        "difference": left + " minus " + right,
        "assigned": len(cases),
        "scored": len(differences),
        "unscored": [k for k in cases if k not in differences],
        "mean_C_delta": mean(differences.values()) if differences else None,
        "wins": sum(v > 0 for v in differences.values()),
        "ties": sum(v == 0 for v in differences.values()),
        "losses": sum(v < 0 for v in differences.values()),
        "gained_correct": [k for k in differences if a[k]["C"] >= 0.5 > b[k]["C"]],
        "lost_correct": [k for k in differences if b[k]["C"] >= 0.5 > a[k]["C"]],
        "by_case": differences,
    }


def bundle(root, cases, rows, grades):
    papers = {}
    for row in rows:
        if text := row.pop("text", None):
            body = "# Question\n\n" + cases[row["case"]] + "\n\n# Manuscript\n\n" + text
            # Identical submissions on the same question get a single pair of ratings.
            code = digest(body)[:24]
            row["paper"] = code
            papers[code] = body
    blind = root / "blind"
    template = {"grader": "", "papers": dict.fromkeys(sorted(papers))}
    if grades:
        if (
            len(grades) != 2
            or any(
                not isinstance(g, dict)
                or not isinstance(g.get("grader"), str)
                or not g["grader"].strip()
                or not isinstance(g.get("papers"), dict)
                or g["papers"].keys() != papers.keys()
                for g in grades
            )
            or len({g["grader"].strip().casefold() for g in grades}) != 2
        ):
            raise ProblemError("Use two distinct human grader IDs and the exact blind template")
        if not (blind / "template.json").is_file() or read(blind / "template.json") != template:
            raise ProblemError("Prepare the blind bundle before grading")
        for code, body in papers.items():
            if (blind / (code + ".md")).read_bytes() != body.encode():
                raise ProblemError("Changed blind manuscript")
        for row in rows:
            if code := row.get("paper"):
                marks = [g["papers"][code] for g in grades]
                if any(mark is not None and not isinstance(mark, dict) for mark in marks):
                    raise ProblemError("Use C/E/A ratings or null")
                row["ratings_received"] = sum(mark is not None for mark in marks)
                row["scores"] = [] if None in marks else marks
    else:
        for code in sorted(papers):
            write(blind / (code + ".md"), papers[code])
        save(blind / "template.json", template)
    return grade(rows)


def summary(report, name):
    lines = [
        "# Matched benchmark results",
        "",
        report["scope"],
        "",
        "| Arm | Assigned | Blocked or absent | Blanks | Awaiting grades | Scored | Mean C | Correct |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    total = len(report["protocol"]["statements"])
    for arm, s in report["scores"].items():
        avg = s["mean"]["C"]
        value = "—" if avg is None else f"{avg:.3f}"
        correct = s["correct"] if s["denominator"] else "—"
        lines.append(
            f"| {arm} | {total} | {s['blocked']} | {s['blanks']} | {s['missing']} | "
            f"{s['denominator']} | {value} | {correct} |"
        )
    lines += ["", "Correct means a mean human correctness rating of at least 0.5.", ""]
    for p in report["pairs"]:
        delta = p["mean_C_delta"]
        detail = (
            f"Mean difference {delta:+.3f} with {p['wins']} wins, {p['ties']} ties and {p['losses']} losses."
            if delta is not None
            else "No paired estimate."
        )
        lines.append(f"- **{p['difference']}** · {p['scored']} of {total} pairs scored. {detail}")
    if "historical_reference" in report:
        lines += [
            "",
            report["accounting"],
            "",
            f"[Published Batch 3 results]({HISTORICAL['source']}) put GPT-6 Astra at 7/10 and ProofCouncil at 9/10. Both used web search. This replay cannot establish superiority over either historical entry.",
        ]
    lines += ["", "## Evidence by question", ""]
    for i, case in enumerate(report["protocol"]["statements"], 1):
        lines += [f"### [Question {i}](../questions/{i:02}.md)", ""]
        for row in report["rows"]:
            if row["case"] != case:
                continue
            stats = row.get("resources", {})
            outcome = row.get("outcome", row["status"])
            if row.get("refusal"):
                outcome = row["refusal"]["reason"]
            details = [row["status"]]
            if outcome != row["status"]:
                details.append(outcome)
            if "attempts" in stats:
                details.append(f"{stats['attempts']} calls")
                details.extend(f"{n} {error}" for error, n in stats["errors"].items())
            if "reported_members" in stats:
                details.append(f"{stats['reported_members']} reported members")
            if paper := row.get("paper"):
                details.append(f"[paper](blind/{paper}.md)")
            lines.append(f"- **{row['arm']}** · " + " · ".join(details))
        lines.append("")
    lines.append(f"[Full results and resource counts]({name}.json)")
    return "\n".join(lines) + "\n"


def compare(wrapper, run, trials, members, minutes, grades, startup_seconds=0):
    if run and not re.fullmatch("[a-f0-9]{16}", run):
        raise ProblemError("Invalid run ID")
    if wrapper is not None:
        m = wrapper["plan"]
        if m["selection"]["split"] != "screen":
            raise ProblemError("Use the development screen only")
        models = {k: Model.model_validate(v) for k, v in m["catalog"].items()}
        ladder.validate(wrapper, models, ladder.statements())
        cases = {j["case"]: j["problem"] for j in m["jobs"]}
        main, baseline = "team", "solo" if m["version"] == 11 else "standard"
        rows = list(ladder_rows(m, run)) if run else []
    else:
        cases = firstproof.batch_three(firstproof.inputs()[1])
        main, baseline = "campaign", "astra_opening"
        rows = list(campaign_rows(cases, run)) if run else []
    rows.extend(
        sorted(
            native_rows(cases, trials, members, minutes, startup_seconds), key=lambda r: r["case"]
        )
    )
    arms = [main, baseline, "ultramath"]
    assigned = {(r["case"], r["arm"]) for r in rows}
    for case in cases:
        for arm in arms:
            if (case, arm) not in assigned:
                rows.append({"case": case, "arm": arm, "status": "blocked", "outcome": "not_run"})
    protocol = {
        "source": wrapper["digest"] if wrapper is not None else "batch3",
        "statements": {k: digest(v) for k, v in cases.items()},
        "members": members,
        "minutes": minutes,
        "model": native.MODEL,
    }
    if startup_seconds:
        protocol["startup_seconds"] = startup_seconds
    root = HOME / "matches" / digest(protocol)[:16]
    for i, question in enumerate(cases.values(), 1):
        write(root / "questions" / f"{i:02}.md", question)
    save(root / "protocol.json", protocol)
    output = root / digest([run, rows])[:16]
    scores = bundle(output, cases, rows, grades)
    report = {
        "scope": "Public replay, unequal budgets. Blanks score zero. Missing grades and blocked arms stay unscored. No automatic winner.",
        "run": run,
        "protocol": protocol,
        "rows": rows,
        "scores": scores,
        "graders": [g["grader"] for g in grades],
        "pairs": [paired(cases, scores, main, arm) for arm in (baseline, "ultramath")],
    }
    if wrapper is None:
        report["historical_reference"] = HISTORICAL
        report["accounting"] = "Campaign includes its opening. Do not add the opening twice."
    name = "scores-" + digest(grades)[:16] if grades else "coverage"
    save(output / (name + ".json"), report)
    write(output / (name + ".md"), summary(report, name))
    print("Exact questions", root / "questions")
    print("Blind bundle", output / "blind")
    print("Host report", output / (name + ".md"))
    for pair in report["pairs"]:
        print(
            pair["difference"],
            pair["scored"],
            "of",
            len(cases),
            "scored, mean C difference",
            pair["mean_C_delta"],
        )
    return report
