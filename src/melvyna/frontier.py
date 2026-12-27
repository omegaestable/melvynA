"""A fixed elementary floor and lossless, source-addressed Erdős handoffs."""

import json
import re
from copy import deepcopy

from .collaboration import HandoffFull
from .context import request_bytes
from .storage import digest

FLOOR = {
    "statement": "L(N) <= (1+o(1)) log N",
    "upper_coefficient": 1,
    "quantifiers": "all N tending to infinity",
    "hypotheses": ["a >= 2", "d >= 1", "k prime terms", "a+(k-1)d <= N"],
    "cases": ["a >= k"],
    "dependencies": ["a >= k", "p < k implies p divides d", "prime number theorem"],
    "source": "docs/erdos-200-target.md#elementary-bound",
    "proof": (
        "If the prime a < k then term a (zero-based) is a(1+d), composite. "
        "Thus a >= k. For any prime p < k not dividing d, the first p terms "
        "meet 0 modulo p, yet all are > p. Hence the product of all primes < k "
        "divides d. For k tending to infinity PNT gives log N >= log d >= "
        "(1+o(1))k. Bounded k is harmless."
    ),
}
GAP = (
    "For each fixed C>1 exclude every sufficiently long k-term prime progression "
    "ending at most exp(Ck), or construct an unbounded family for one fixed C. "
    "Even one exceptional progression matters."
)
PROMPT = """
Preserve the supplied elementary floor, all boundary cases and dependencies.
On revision include a single line STRENGTH: unchanged inside DERIVATION or as a
TeX comment if retaining the floor. If changing it, put a one-line JSON object
after STRENGTH: with upper_coefficient, quantifiers, hypotheses, cases,
dependencies and explanation. Distinguish a scoped result from the global bound.
Do not reopen a < k or assume that a = k is impossible.
"""


def changes(before, after):
    """Compare declared mathematical contracts, without inferring equivalence from prose."""
    flags = []
    coefficient = after.get("upper_coefficient")
    if type(coefficient) not in (int, float) or not 0 <= coefficient <= before["upper_coefficient"]:
        flags.append("weaker or missing upper bound")
    if after.get("quantifiers") != before["quantifiers"]:
        flags.append("changed quantifiers")
    for key, description in (
        ("hypotheses", "changed hypotheses"),
        ("cases", "changed cases"),
        ("dependencies", "lost dependency"),
    ):
        value = after.get(key)
        if (
            not isinstance(value, list)
            or not all(isinstance(v, str) for v in value)
            or (
                not set(before[key]) <= set(value)
                if key == "dependencies"
                else set(value) != set(before[key])
            )
        ):
            flags.append(description)
    return flags


def compare(text):
    matches = re.findall(r"(?m)^(?:%[ \t]*)?STRENGTH:[ \t]*(.+)$", text)
    flags = []
    explanation = ""
    if len(matches) != 1:
        flags.append("missing or ambiguous strength declaration")
    elif matches[0].strip() != "unchanged":
        try:
            spec = json.loads(matches[0])
        except ValueError:
            spec = None
        if isinstance(spec, dict):
            flags.extend(changes(FLOOR, spec))
            if isinstance(spec.get("explanation"), str):
                explanation = spec["explanation"].strip()
        else:
            flags.append("malformed strength declaration")
    # Catch the known regression even when the declaration says unchanged.
    compact = (
        re.sub(r"[\s$\\{}]+", "", text)
        .replace("≤", "<=")
        .replace("leq", "<=")
        .replace("le(", "<=(")
    )
    if re.search(r"(?:L\(N\)|k)<=[(]?(?:[2-9]\d*|1\d+)(?:\+o\(1\)|[)]?log)", compact):
        flags.append("weaker displayed coefficient")
    if re.search(
        r"(?i)(?:open|unresolved|remaining|unknown)[^.\n]{0,60}a\s*(?:≤|<=|<|\\leq?)\s*k\b"
        r"|a\s*(?:≤|<=|<|\\leq?)\s*k\b[^.\n]{0,60}(?:open|unresolved|unknown)",
        text,
    ):
        flags.append("reopened elementary case")
    return {
        "baseline": digest(FLOOR),
        "revision": digest(text),
        "flags": flags,
        "explanation": explanation,
        "allow": not flags or bool(explanation),
    }


def packet(target, argument, gap, test, *, source, objections=(), dependencies=None, omitted=None):
    if not all(isinstance(v, str) and v.strip() for v in (target, argument, gap, test, source)):
        raise HandoffFull("An indivisible proof packet is missing a required field")
    return {
        "version": 1,
        "target": target,
        "established": deepcopy(FLOOR),
        "candidate": {
            "argument": argument,
            "dependencies": dependencies or {},
            "sha256": digest(argument),
            "source_sha256": source,
            "status": "unverified",
        },
        "open_implication": gap,
        "objections": [{"finding": v, "disposition": "open"} for v in objections],
        "test": test,
        "interpretation": "Success applies only to the stated implication. Failure leaves the target open.",
        "omitted": omitted or {},
    }


def reconstruct(frozen, argument, dependencies):
    """Require equality of the complete selected derivation, including all equations."""
    candidate = frozen["candidate"]
    return (
        frozen["version"] == 1
        and frozen["established"] == FLOOR
        and candidate["argument"] == argument
        and candidate["sha256"] == digest(argument)
        and candidate["dependencies"] == dependencies
    )


def pack_memory(memory, fits, *, evidence=()):
    """Drop whole uncited background fields only. fits measures the serialized request."""
    if fits(memory):
        return memory
    from .context import focused_memory

    result = focused_memory(memory, evidence)
    optional = ("recent_leads", "literature", "slab_controls")
    result = dict(result)
    omitted = dict(result.get("omitted_background_sha256", {}))
    for key in optional:
        if fits(result):
            break
        if key not in result:
            continue
        value = result.pop(key)
        # An explicitly cited field remains mandatory.
        if key in json.dumps([result, evidence], ensure_ascii=False):
            result[key] = value
            continue
        omitted[key] = digest(value)
        result["omitted_background_sha256"] = omitted
    if not fits(result):
        raise HandoffFull(
            f"Complete proof packet needs decomposition ({request_bytes(result)} memory bytes)"
        )
    return result
