"""Closed-book operational gate. No claim of semantic or formal verification."""

import json
import re
from graphlib import TopologicalSorter
from typing import Annotated, Literal

from pydantic import Field, StringConstraints, model_validator

from .domain import Record
from .roles import BASE_POLICY
from .storage import digest

SOLVE = (
    BASE_POLICY
    + """
Solve the exact entire question. Verify all hypotheses and boundary cases. A disproof
must exhibit a witness meeting every hypothesis. Verify or refute suggested routes.
Return only JSON with keys intent (proof, disproof or partial), manuscript (complete
anonymous argument), best (strongest supported claim), gap (first missing implication
or none), test (next concrete check), obligations (object keyed by claim ID).
Use the literal key target for the conclusion. Connect every nontrivial theorem,
lemma and citation to target through explicit premises. Provide a derivation even
when a theorem is remembered as standard. Mark every unsupported import as lead. Each entry has
statement, hypotheses, premises (list of IDs), support (derived, cited or lead),
derivation (actual proof or explicit missing step), locator (precise version and theorem
for citations, empty otherwise). Closed book: independently derive even cited steps.
Unverified imports, equivalent restatements as premises or unresolved steps require
partial. Never identify authors, providers or reviewers."""
)
REVIEW = (
    BASE_POLICY
    + """
Independently reconstruct the exact proof or disproof. Search for a counterexample.
Check every hypothesis, quantifier, boundary and cited application. Identify omitted
dependencies and circular or equivalent assumptions. An unverified import is a gap.
Return only JSON with verdict (pass, gap, invalid or uncertain), hardest (reconstruct
the hardest inference explicitly), finding (none only on pass), test (independent
check) and checks (object keyed by every obligation ID, each value an object with
status verified, lead or rejected and reason giving the reconstruction). No pass
with any missing or unsupported step. Do not suggest new proof routes."""
)
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Evidence = Annotated[str, StringConstraints(strip_whitespace=True, min_length=24)]


def parse_packet(schema, text):
    """Accept one JSON value, optionally fenced. Never edit the recorded manuscript."""
    fence = re.fullmatch(
        r"\s*```(?:json)?[ \t]*\r?\n(.*?)\r?\n```\s*", text, re.IGNORECASE | re.DOTALL
    )

    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key.strip() != key or key in obj:
                raise ValueError("Ambiguous structured key")
            obj[key] = value
        return obj

    value = json.loads(fence[1] if fence else text, object_pairs_hook=unique)
    return schema.model_validate(value, strict=True)


class Obligation(Record):
    statement: Text
    hypotheses: Text
    premises: list[Text]
    support: Literal["derived", "cited", "lead"]
    derivation: Text
    locator: str


def normalized(text):
    return re.sub(r"\W+", "", text.casefold())


class Candidate(Record):
    intent: Literal["proof", "disproof", "partial"]
    manuscript: Text
    best: Text
    gap: Text
    test: Text
    obligations: dict[Text, Obligation]

    @model_validator(mode="after")
    def graph(self):
        graph = {key: row.premises for key, row in self.obligations.items()}
        if set(TopologicalSorter(graph).static_order()) != set(graph):
            raise ValueError("Unknown premise")
        return self

    def complete(self, question):
        rows = self.obligations
        if self.intent == "partial" or self.gap.casefold() != "none" or "target" not in rows:
            return False
        needed = set()
        queue = ["target"]
        while queue:
            key = queue.pop()
            if key not in needed:
                needed.add(key)
                queue.extend(rows[key].premises)
        if needed != rows.keys():
            return False
        targets = {normalized(question), normalized(rows["target"].statement)}
        for key, row in rows.items():
            if (
                row.support == "lead"
                or (key == "target" and row.support != "derived")
                or (row.support == "cited" and len(row.locator) < 8)
                or len(row.derivation) < 24
                or normalized(row.derivation) in targets | {normalized(row.statement)}
                or (key != "target" and normalized(row.statement) in targets)
                or "target" in row.premises
            ):
                return False
        return True


class Check(Record):
    status: Literal["verified", "lead", "rejected"]
    reason: Evidence


class Report(Record):
    verdict: Literal["pass", "gap", "invalid", "uncertain"]
    hardest: Evidence
    finding: Text
    test: Text
    checks: dict[Text, Check] = Field(min_length=1)

    def passes(self, candidate):
        return (
            self.verdict == "pass"
            and self.finding.casefold() == "none"
            and self.checks.keys() == candidate.obligations.keys()
            and all(check.status == "verified" for check in self.checks.values())
        )


def milestone(question, text, reviews, excluded):
    candidate = parse_packet(Candidate, text)
    return (
        candidate.complete(question)
        and len(reviews) == 2
        and len({r["family"] for r in reviews}) == 2
        and all(
            r["family"] not in excluded
            and r["statement"] == digest(question)
            and r["candidate"] == digest(text)
            and Report.model_validate(r["report"]).passes(candidate)
            for r in reviews
        )
    )
