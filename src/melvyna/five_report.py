"""Human-readable projections of immutable five-question parent evidence."""

from contextlib import closing

from .five_protocol import BUDGET, IDS, agenda
from .providers import PROFESSOR, SOL
from .storage import save, write
from .theory import Theory


def questions(folder, prompts):
    for p in IDS:
        write(folder / (p + ".md"), prompts[p])


def synthesis(graph, log, slot, entry, plan, rows):
    review = entry["review"]
    heading = f"{slot} · {review['state']} · lead {review['lead']}"
    lines = [
        f"# {heading}",
        "",
        "Unverified proposals. No independent campaign votes.",
        "",
        review["reason"],
        "",
        "## Strongest surviving argument",
        "",
        review["synthesis"],
        "",
        "## Remaining obstacle",
        "",
        review["obstacle"],
        "",
        "## Routing evidence",
        "",
        "Distinct proposed gains · " + (", ".join(entry["gains"]) or "none"),
        "",
        "Reasons for steering · " + (", ".join(entry["steer_because"]) or "none"),
    ]
    if entry.get("omitted_prior_rounds"):
        lines.extend(
            [
                "",
                (
                    f"Context limit omitted the oldest {entry['omitted_prior_rounds']} prior assessments. "
                    "All five current answers were included. Earlier texts remain in the journal."
                ),
            ]
        )
    source = f"{log.id}/{slot}#{rows[slot]['receipt']}"
    prefix = slot.split("/")[0] + "/"
    for p in IDS:
        item = review["priorities"][p]
        lines.extend(["", f"## {p} · {item['outcome']}", ""])
        for key in (
            "contribution",
            "value",
            "overlap",
            "check",
            "gap",
            "brief",
            "test",
            "acceptance",
        ):
            lines.extend([f"**{key.title()}**", "", item[key], ""])
        answer = rows[prefix + p]["receipt"]
        graph.add(
            "candidate",
            item["contribution"],
            source=f"{log.id}/{prefix}{p}#{answer}",
            hypotheses=plan["prompts"][p],
            derivation=log.get(answer)["text"],
            gap=item["gap"],
            experiment=item["test"],
            model=PROFESSOR,
            assessment=source,
            outcome=item["outcome"],
            check=item["check"],
            overlap=item["overlap"],
            value=item["value"],
        )
    graph.add(
        "candidate",
        review["synthesis"],
        source=source,
        hypotheses=log.manifest["protocol"]["root"],
        derivation=review["manuscript"] or review["synthesis"],
        gap=review["obstacle"],
        model=SOL,
        lead=review["lead"],
    )
    return "\n".join(lines) + "\n"


def export(log, root, summary, results):
    rows = {row["slot"]: row for row in log.rows()}
    held = sum(round(r["reserve"] * 1e6) for r in rows.values())
    status = results.get("result/root", {})
    errors = [s for s, row in rows.items() if row["status"] != "ok"]
    state = status.get("status", "pending or interrupted" if errors else "open")
    if "blocker" in results:
        state = "blocked"
    lines = [
        "# Erdős 200 · " + state,
        "",
        log.manifest["protocol"]["root"],
        "",
        (
            f"Parent `{log.id}` · USD {held / 1e6:.6f} reserved of 200.00 · "
            f"USD {(BUDGET - held) / 1e6:.6f} unreserved. Actual charges unknown."
        ),
        "",
        results.get("blocker", {}).get("reason")
        or status.get("interruption", "All new mathematics is unverified."),
        "",
        (
            "[Usage and receipts](summary.json) · [Frozen evidence](evidence.json) · "
            "[Initial mathematical review](baseline.md) · [Theory](theory.md)"
        ),
        "",
    ]
    write(root / "baseline.md", log.manifest["baseline"])
    timeline = []
    theory = ["# Mathematical record", "", "All entries are proposals.", ""]
    with closing(Theory(log.path)) as graph:
        for label in sorted(key for key in results if key.endswith("/plan")):
            name = label.split("/")[0]
            prefix = name + "/"
            plan = results[label]
            questions(root / name / "questions", plan["prompts"])
            current = plan["prompts"]
            lines.extend([f"## {name} · {plan['output']} output tokens per blind attempt", ""])
            for lane in (*IDS, "synthesis", "steering", "replan"):
                slot = prefix + lane
                row = rows.get(slot)
                link = f"[{lane}]({name}/questions/{lane}.md)" if lane in IDS else lane
                if not row:
                    if lane in IDS:
                        lines.append(f"- {link} · waiting")
                    continue
                receipt = log.get(row["receipt"]) if row["receipt"] else {}
                detail = receipt.get("error") or row["status"]
                path = root / name / (lane + ".md")
                if slot in results:
                    entry = results[slot]
                    review = entry["review"]
                    if lane == "synthesis" and entry["steer_because"] and not review["manuscript"]:
                        questions(
                            root / name / "provisional",
                            agenda(log.manifest["originals"], review),
                        )
                        lines.append(f"- [Provisional agenda before steering]({name}/provisional/)")
                    body = synthesis(graph, log, slot, entry, plan, rows)
                    write(path, body)
                    theory.append(body)
                    timeline.append({"stage": slot, **entry})
                    if review["manuscript"]:
                        write(root / "blind" / "question.md", log.manifest["protocol"]["root"])
                        write(root / "blind" / "manuscript.md", review["manuscript"])
                        lines.append(
                            "- [Root manuscript for two independent reviews](blind/manuscript.md)"
                        )
                elif receipt.get("text"):
                    write(path, receipt["text"])
                if receipt.get("searches"):
                    save(root / name / "searches.json", receipt["searches"])
                    lines.append(f"- [Search provenance]({name}/searches.json)")
                    if prefix + "replan" in results:
                        theory.extend(
                            [f"## {name} · Unverified literature leads", "", receipt["text"], ""]
                        )
                        graph.add(
                            "candidate",
                            "Literature leads and proposed route changes",
                            source=f"{log.id}/{slot}#{row['receipt']}",
                            model=PROFESSOR,
                            derivation=receipt["text"],
                            searches=receipt["searches"],
                            gap="Check each cited result and its range independently.",
                        )
                if receipt.get("text"):
                    detail = f"[{detail}]({name}/{lane}.md)"
                lines.append(f"- {link} · {detail} · USD {row['reserve']:.6f} reserved")
            if prefix + "next" in results:
                current = results[prefix + "next"]
                questions(root / name / "next", current)
                lines.append(f"- [Next five questions]({name}/next/)")
            lines.append("")
        if timeline:
            latest = timeline[-1]["review"]
            track = [
                "## Progress by stage",
                "",
                "| Assessment | Lead | Proposed gains | Why steer |",
                "| --- | --- | --- | --- |",
            ]
            for item in timeline:
                stage = item["stage"]
                proposal = item["review"]
                gains = ", ".join(item["gains"]) or "none"
                why = ", ".join(item["steer_because"]) or "—"
                track.append(
                    f"| [{stage}]({stage}.md) · {proposal['state']} | {proposal['lead']} "
                    f"| {gains} | {why} |"
                )
            lines[4:4] = [
                f"## Latest assessment · {latest['state']} · lead {latest['lead']}",
                "",
                latest["reason"],
                "",
                latest["synthesis"],
                "",
                "### Remaining obstacle",
                "",
                latest["obstacle"],
                "",
                *track,
                "",
            ]
        if any(key.endswith("/plan") for key in results):
            questions(root / "current", current)
    summary.update(status=state, reserved_usd=held / 1e6, unreserved_usd=(BUDGET - held) / 1e6)
    save(root / "summary.json", summary)
    save(root / "evidence.json", results)
    save(root / "progress.json", timeline)
    write(root / "theory.md", "\n".join(theory))
    write(root / "index.md", "\n".join(lines) + "\n")
    return root / "index.md"
