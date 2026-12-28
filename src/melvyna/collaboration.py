"""Complete mathematical notes and reproducible, question-scoped handoffs."""

import re

from .credentials import ProblemError
from .storage import digest

MEMORY = """Treat shared work as unverified mathematics. Keep hypotheses and scope explicit.
Give a complete derivation or counterexample, including any unresolved dependencies.
Include separate lines CLAIM: <precise result>, USES: <comma-separated supplied IDs or none>,
and GAP: <one missing implication and a concrete next test>. Cite only work you used.
If a result is already present, attack its first open dependency or strengthen its scope.
If you only rediscovered it in different words, include REPEATS: <one supplied ID>."""

SOL_BRIEF = """Work as a mathematical postdoc on the stated obstruction. Check the preceding
argument line by line, give a genuinely stronger proof or repair the first false step.
Return a self-contained mathematical note under 6000 UTF-8 bytes. Give Kimi a specific
lemma to prove or refute. Address any supplied Professor tasks individually by ID."""

INTEGRATE = """Recompute the disputed steps after the student and postdoc contributions.
For every assigned task include a separate line TASK <id>: OPEN, REFUTED or RESOLVED
followed on that line by a mathematical reason. End with a separate GAP: line stating
one narrower question, with exact hypotheses, still needed for this obstruction."""

RECOVERY = (
    (
        "Isolate the weakest sufficient implication in the latest argument and prove it in "
        "a nontrivial restricted case. Identify precisely what prevents extension."
    ),
    (
        "Construct a boundary example against the last proposed implication. Derive the "
        "minimal additional hypothesis that excludes it."
    ),
    (
        "Replace the failing estimate or construction with an independent reduction and "
        "prove exactly how it would discharge the residual gap."
    ),
    "Compare the surviving reductions and isolate one decisive test of necessity.",
)


def field(text, label):
    match = re.search(rf"^{label}:[ \t]*(.+)$", text, re.MULTILINE)
    return match[1].strip() if match else ""


class HandoffFull(ProblemError):
    """Keep the draft and reviews available if a complete collaboration packet cannot fit."""


class Board:
    """One board per question and contributing family, in deterministic seat order."""

    def __init__(self, log, question, author):
        self.log = log
        self.question = digest(question)
        self.author = author
        self.notes = {}
        self.first = {}

    def add(self, slot, model, text, supplied=(), *, source=None):
        if not text.strip():
            return
        claim = field(text, "CLAIM") or text
        # Preserve case, signs, relation direction and mathematical punctuation.
        key = " ".join(claim.split())
        cited = {item.strip() for item in field(text, "USES").split(",")}
        if self.log.manifest.get("expert_protocol") == 2:
            cited = {item.strip(" \x60[]") for item in cited}
        panel = slot.split("/")[0]
        repeat = field(text, "REPEATS")
        reported = next(
            (ref for ref in supplied if repeat and (ref == repeat or ref == f"{panel}/{repeat}")),
            None,
        )
        entry = {
            "id": slot,
            "question": self.question,
            "author": self.author,
            "model": model,
            "text": text,
            "sha256": digest(text),
            "supplied": list(supplied),
            "uses": [
                ref
                for ref in supplied
                if ref in cited or (ref.startswith(panel + "/") and ref.split("/", 1)[1] in cited)
            ],
            "gap": field(text, "GAP"),
            "duplicate_of": self.first.get(key) or reported,
            "duplicate_basis": "matching claim"
            if key in self.first
            else "reported"
            if reported
            else None,
            "source": source,
        }
        self.first.setdefault(key, reported or slot)
        if self.log.checkpoint("memory/" + slot, entry) != entry:
            raise ProblemError("Mathematical handoff changed on replay")
        self.notes[slot] = entry

    def select(self, fits, *, priority=(), required=(), candidates=None):
        """Evict whole lower-priority notes. Never splice the middle out of a proof."""
        selected = {}
        available = self.notes if candidates is None else candidates
        for slot in dict.fromkeys([*required, *priority, *reversed(available)]):
            if slot not in self.notes:
                if slot in required:
                    raise ProblemError("Missing required mathematical contribution")
                continue
            entry = self.notes[slot]
            if slot not in required and slot not in priority and entry["duplicate_of"]:
                continue
            trial = {**selected, slot: entry["text"]}
            if fits(trial):
                selected = trial
            elif slot in required:
                raise HandoffFull("Complete required derivation exceeds the input allowance")
        return selected

    def redirect(self, recent, role):
        for slot in recent:
            entry = self.notes.get(slot)
            if entry and entry["duplicate_of"] in self.notes:
                original = self.notes[entry["duplicate_of"]]
                return {
                    "repeated": slot,
                    "original": original["id"],
                    "assignment": (
                        "Refute the proposed extension with a boundary example."
                        if role
                        in {
                            "skeptic",
                            "boundary_cases",
                            "obstruction",
                            "hypothesis_auditor",
                            "quantifier_auditor",
                            "error_auditor",
                            "postdoc_tester",
                            "reconciler",
                        }
                        else "Derive a strict strengthening under explicit hypotheses."
                    ),
                    "test": original["gap"]
                    or entry["gap"]
                    or "Find a strict extension or a counterexample.",
                }


def task_coverage(tasks, opinion):
    result = {}
    for task in tasks:
        key = task["id"]
        matches = re.findall(
            rf"^TASK {re.escape(key)}:[ \t]*(OPEN|REFUTED|RESOLVED)[ \t]+(\S.*)$",
            opinion,
            re.MULTILINE,
        )
        if len(matches) == 1:
            status, reason = matches[0]
            result[key] = {"status": status, "reason": reason.strip()}
    return result
