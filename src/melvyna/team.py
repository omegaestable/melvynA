"""Additional same-family work for a frozen, opt-in research team."""

import asyncio
import re
import time

from .context import request_bytes, worker_limit
from .credentials import ProblemError
from .roles import BASE_POLICY
from .scheduler import worker_request
from .storage import digest

NOTE = """
Return a short mathematical note with separate CLAIM, HYPOTHESES, USES, DERIVATION,
FAILURE, GAP and TEST labels followed by colons. Cite supplied IDs only. Prove one useful
implication or check one decisive obstruction in detail. If a step is conjectural, say so.
Keep the note within 5000 UTF-8 bytes. Never infer the target from a restricted result."""

LENSES = {
    "reverse": """Work backwards from the exact conclusion. Find a weaker sufficient
criterion. Prove the bridge including all quantifiers. Identify what an example refuting
the criterion would actually settle.""",
    "structure": """Find a structural invariant, normal form or equivalence that removes
inessential choices. Prove that it preserves the disputed property, including the lift
back to the original objects. If it fails, exhibit the incompatible witnesses.""",
    "extremal": """Locate the first nontrivial boundary or extremizer. Test a change in
one hypothesis and use the failure to derive a necessary condition for a solution.
Verify any example directly from the definitions.""",
    "bridge": """Read the numbered routes as alternatives. Build the shortest chain
from exact hypotheses to conclusion. Prove the missing link between two routes or
exhibit precisely why their witnesses or parameter ranges cannot coexist.""",
    "countermodel": """Attack the most promising common premise. Seek a model satisfying
the inputs but violating that premise. Recompute signs, endpoint values and quantifier
order. Distinguish a broken approach from a disproof of the actual statement.""",
    "synthesis": """Reconcile conflicting routes by redoing the decisive calculation.
Prefer the shortest dependency chain with justified premises. Identify the indispensable
lemma, prove its exact consequence for the target, and give its sharpest test. Credit
the input IDs. Flag every residual assumption and each discarded shortcut with a reason.
If expert tasks were supplied, identify which derivation or countertest addresses each.""",
}

CLEANER = """Edit the anonymous article for a working mathematician. Preserve every quantifier,
assumption, inference, exceptional case, citation and direction. Consolidate notation, define
symbols before use and remove redundant discussion. Never invent a premise or shorten a hard
step to a slogan. Return the complete article with the identical STATUS line. If new mathematics
is needed, return only RESEARCH followed by the location and reason. Do not identify yourself."""
REGRESSION = """Compare the baseline and proposed edit against the exact problem, line by line.
Recompute the decisive step and trace each hypothesis into its use. Return exactly one first
line KEEP if every mathematical dependency survives, RESTORE if an edit introduced a regression
or you are unsure, or RESEARCH if the baseline itself has a mathematical gap. Follow with the
precise passage and a checkable reason. This is an editorial comparison, never a proof vote."""


def expand(m, *, compact=False):
    if m.get("allow_openai") or not m.get("solution"):
        raise ProblemError("Expanded team requires a worker-only solve policy")
    m["team"] = {k: BASE_POLICY + "\n" + v + NOTE for k, v in LENSES.items()}
    m["team"].update(
        cleaner=BASE_POLICY + "\n" + CLEANER, regression=BASE_POLICY + "\n" + REGRESSION
    )
    if m.get("review_format") == 2:
        m["team"]["cleaner"] = m["team"]["cleaner"].replace(
            "with the identical STATUS line.",
            "with first line exactly STATUS: PROOF for intent proof or STATUS: DISPROOF for intent disproof. The baseline omits this line.",
        )
    if compact:
        m["team"] = {k: m["team"][k] for k in ("bridge", "countermodel")}
    m["limits"]["calls"] += len(m["team"])
    width = 2 if compact and m["kind"] == "research" else 4
    m["limits"].update(parallel=width, author_seconds=420)
    m["model_parallel"] = {job["seats"]["author"]: width for job in m["jobs"]}


def pack(s, model, prompt, base, notes):
    """Pack complete evidence in explicit priority order, recording what did not fit."""
    packet = {**base, "evidence": {}}
    omitted = {}
    for key, text in notes.items():
        if not text:
            continue
        packet["evidence"][key] = text
        req = worker_request(s, model, prompt, packet)
        if request_bytes(req) > min(s.cap["input"], worker_limit(s, model)):
            del packet["evidence"][key]
            omitted[key] = digest(text)
    return packet, omitted


async def _note(s, job, role, packet):
    slot = job["id"] + "/team/" + role
    mid = job["seats"]["author"]
    saved = s.log.result("team/" + slot)
    if saved:
        if saved["packet"] != digest(packet):
            raise ProblemError("Team input changed on replay")
        return saved["text"]
    text = ""
    try:
        r = await s.ask(slot, role, mid, s.manifest["team"][role], packet)
        ok = r.status == "ok" and r.actual == mid and bool(r.text.strip())
        if ok:
            text = r.text.strip()
        status = "ok" if ok else r.error or "missing or mismatched contribution"
    except ProblemError as exc:
        if s.log.call(slot):
            raise
        status = str(exc)
    s.log.checkpoint("team/" + slot, {"packet": digest(packet), "status": status, "text": text})
    return text


async def develop(s, job, base, routes, author_prompt):
    """Independent roots, complementary tests, then one mathematical synthesis."""
    key, mid = job["id"], job["seats"]["author"]
    notes = dict(routes)
    if lead := s.manifest.get("native_lead"):
        if lead["model"] != mid or s.manifest["kind"] != "research":
            raise ProblemError("Incompatible native contribution")
        notes = {"unverified_native": lead["text"], **notes}
    for wave in (("reverse", "structure", "extremal"), ("bridge", "countermodel"), ("synthesis",)):
        if wave[0] not in s.manifest["team"]:
            continue

        async def attempt(role, notes=notes):
            # The first three branches get no proposed solution.
            packet, omitted = pack(
                s,
                mid,
                s.manifest["team"][role],
                base,
                {} if role in ("reverse", "structure", "extremal") else notes,
            )
            s.log.checkpoint(f"omitted/{key}/{role}", omitted)
            return await _note(s, job, role, packet)

        out = await asyncio.gather(*(attempt(role) for role in wave))
        notes = {**dict(zip(wave, out, strict=True)), **notes}
    packet, omitted = pack(s, mid, author_prompt, base, notes)
    s.log.checkpoint(
        "synthesis/" + key,
        {
            "included": {k: digest(v) for k, v in packet["evidence"].items()},
            "omitted": omitted,
            "note": notes.get("synthesis", ""),
        },
    )
    return packet


async def edit(s, job, intent, body):
    """One before-review edit. Never rewrite a partial or edit after the final votes."""
    from .workflows import manuscript

    key = "edition/" + job["id"]
    if saved := s.log.result(key):
        if saved["baseline"] != digest(body):
            raise ProblemError("Editing baseline changed")
        return saved["intent"], saved["body"]

    chosen, decision, reason = body, "restore", "No usable independent comparison"
    base = {"original": job["problem"], "baseline": body, "intent": intent}
    slot = job["id"] + "/team/cleaner"
    if s.log.call(slot) or (s.log.remaining() >= 4 and s._stop("cleaner") > time.time() + 60):
        draft = await _note(s, job, "cleaner", base)
        kind, edited = manuscript(draft)
        if kind == intent and edited and edited != body:
            note = await _note(s, job, "regression", {**base, "edit": edited})
            label, _, detail = note.partition("\n")
            if label.strip() in {"KEEP", "RESTORE", "RESEARCH"} and len(detail.strip()) >= 24:
                decision, reason = label.strip().lower(), detail.strip()
                if decision == "keep":
                    chosen = edited
                elif decision == "research":
                    intent, chosen = "partial", body + "\n\nUnresolved editorial check\n" + reason
        elif re.fullmatch(r"RESEARCH\r?\n.{24,}", draft, re.DOTALL):
            decision, reason = "research", draft.partition("\n")[2]
            intent, chosen = "partial", body + "\n\nUnresolved editorial check\n" + reason
    s.log.checkpoint(
        key,
        {
            "baseline": digest(body),
            "decision": decision,
            "reason": reason,
            "intent": intent,
            "body": chosen,
            "selected": digest(chosen),
        },
    )
    return intent, chosen
