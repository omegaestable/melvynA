"""Mathematical state is independent of provider and transport state."""

import re
from graphlib import CycleError, TopologicalSorter
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .credentials import ProblemError
from .storage import digest


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, validate_assignment=True)


class Claim(Record):
    id: str = Field(min_length=1)
    statement: str = Field(min_length=1)
    scope: Literal["target", "direction", "lemma", "restricted", "experiment"]
    premises: list[str] = []
    evidence: list[str] = []
    support: Literal["conjecture", "heuristic", "computed", "cited", "argument", "lean_checked"] = (
        "conjecture"
    )
    review: Literal[
        "pending", "disputed", "refuted", "double_reviewed", "human_accepted", "stale"
    ] = "pending"
    objections: list[str] = []
    supersedes: str | None = None


class Ledger(Record):
    claims: dict[str, Claim]

    @model_validator(mode="after")
    def validate_graph(self):
        if any(k != c.id or set(c.premises) - self.claims.keys() for k, c in self.claims.items()):
            raise ValueError("Unknown premise or inconsistent ID")
        try:
            TopologicalSorter({k: c.premises for k, c in self.claims.items()}).prepare()
        except CycleError:
            raise ValueError("Circular argument") from None
        return self

    def revise(self, updated: Claim):
        old = self.claims[updated.id]
        values = self.model_copy(deep=True).claims
        values[updated.id] = updated.model_copy(
            update={"review": "pending", "supersedes": digest(old.model_dump())}
        )
        revised = Ledger(claims=values)
        changed = {updated.id}
        for k in TopologicalSorter(
            {k: c.premises for k, c in revised.claims.items()}
        ).static_order():
            if changed.intersection(revised.claims[k].premises):
                revised.claims[k].review = "stale"
                changed.add(k)
        return revised

    def closed(self, key):
        c = self.claims[key]
        return (
            c.review in {"double_reviewed", "human_accepted"}
            and bool(c.evidence)
            and c.support in {"argument", "cited", "lean_checked"}
            and not c.objections
            and all(self.closed(p) for p in c.premises)
        )


class Review(Record):
    statement: str
    candidate: str
    role: Literal["referee_a", "referee_b"]
    family: str
    verdict: Literal["pass", "gap", "invalid", "uncertain"]
    crux: str
    finding: str
    test: str


def parse_review(text, problem, proof, role, family, *, review_format=1):
    match = re.fullmatch(
        r"VERDICT:\s*(PASS|GAP|INVALID|UNCERTAIN)\s*\nCRUX:\s*(.+?)\nFINDING:\s*(.+?)\nTEST:\s*(.+)",
        text.strip(),
        re.DOTALL,
    )
    if match and all(x.strip() for x in match.groups()):
        verdict, crux, finding, test = match.groups()
        # Preserve the original receipt. Only canonicalize a standalone no-finding token.
        if (
            review_format == 2
            and verdict == "PASS"
            and finding.strip().upper() in ("NONE", "NONE.")
        ):
            finding = "NONE"
        if verdict == "PASS" and (finding.strip().upper() != "NONE" or len(crux.strip()) < 35):
            verdict = "UNCERTAIN"
    else:
        verdict, crux, finding, test = (
            "UNCERTAIN",
            "",
            "Unparseable review",
            "Review the raw artifact",
        )
    return Review(
        statement=digest(problem),
        candidate=digest(proof),
        role=role,
        family=family,
        verdict=verdict.lower(),
        crux=crux,
        finding=finding,
        test=test,
    )


def gate(problem, proof, reports, contributors):
    return (
        bool(proof.strip())
        and len(reports) == 2
        and {r.role for r in reports} == {"referee_a", "referee_b"}
        and len({r.family for r in reports}) == 2
        and all(
            r.family not in contributors
            and r.statement == digest(problem)
            and r.candidate == digest(proof)
            and r.verdict == "pass"
            and r.finding.upper() == "NONE"
            and len(r.crux) >= 35
            and r.test
            for r in reports
        )
    )


class Blocker(Record):
    question: str = Field(min_length=20)
    definitions: str = Field(min_length=1)
    established_inputs: str = Field(min_length=1)
    attempts: dict[str, str]
    countertest: str = Field(min_length=10)
    independent_diagnosis: str = Field(min_length=10)
    routine_dependencies: list[str]
    alternative_ready: bool
    hard_mathematics: bool


def hard_obstruction(blocker):
    return not (
        not blocker.hard_mathematics
        or blocker.routine_dependencies
        or blocker.alternative_ready
        or len(
            {
                k.strip().casefold()
                for k, v in blocker.attempts.items()
                if k.strip() and len(v.strip()) >= 10
            }
        )
        < 2
        or len(
            {
                v.strip().casefold()
                for k, v in blocker.attempts.items()
                if k.strip() and len(v.strip()) >= 10
            }
        )
        < 2
    )


def qualify(blocker, manifest, remaining, seconds, *, professor_output=None):
    cap = manifest["limits"]
    if (
        manifest["kind"] != "research"
        or manifest.get("mode") != "live"
        or not manifest.get("allow_openai")
        or not hard_obstruction(blocker)
        or remaining < 6
        or seconds <= cap["review_seconds"] + 60
    ):
        raise ProblemError("Professor gate closed")
    # The operator supplies conservative USD per million bounds for this call.
    rates = manifest.get("price_ceiling", {})
    if not all(rates.get(k, 0) > 0 for k in ("input", "output")):
        raise ProblemError("No Professor price bound")
    cost = (
        cap["input"] * rates["input"]
        + (professor_output or cap.get("professor_output", cap["output"])) * rates["output"]
    ) / 1_000_000
    if not 0 < cost <= cap.get("usd", 0):
        raise ProblemError("No Professor cost reserve")
    return cost
