"""One mathematical objective for research, joint campaigns and controls."""

import re

from .domain import Review, gate
from .roles import BASE_POLICY, SYNTHESIS
from .storage import digest

RAILS = """
Start with the exact target and the shortest sufficient chain of implications.
Distinguish necessity, sufficiency and equivalence. Preserve simultaneous witnesses,
the order of choices, exceptional sets and any dependence of constants. If two
arguments conflict, recompute the first disputed inference from definitions.
Do not promote an average estimate to a pointwise assertion, a finite search to
a universal proof, or a failed construction to a counterexample. Verify each bridge.
In the manuscript explain the governing idea before its technical implementation.
If partial, give exactly four plain headings in this order, each starting a line.
BEST: one self-contained proposition including its precise hypotheses and scope
DERIVATION: its entire argument from definitions or verified inputs
GAP: the weakest missing premise and precisely what would follow from it
TEST: an example or new method that would settle that premise
If no proposition survives, put NONE under BEST. Do not name any contributor.
"""
SOLVE = (
    BASE_POLICY
    + RAILS
    + SYNTHESIS
    + """
Solve the entire original problem. Check every quantifier, boundary case and requested
construction. Reconstruct the decisive inference independently. Attack the weakest
step, replace any false lemma, and try a different route if necessary. A failed route
does not refute the target. Only a counterexample satisfying every hypothesis counts.
First line exactly STATUS: PROOF or STATUS: DISPROOF for a complete resolution.
Follow with a self-contained LaTeX article proving every nonstandard step. Include
amsmath, amssymb and amsthm. Declare every theorem environment you use.
No Markdown fences or display wrapper around the article.
If still stuck use STATUS: PARTIAL for private working notes only. Identify the exact
missing inference and a genuinely different approach for the next attempt. Never bluff."""
)
REVISE = (
    SOLVE
    + """
Rebuild the full manuscript. Test each objection independently and resolve it explicitly.
If the previous route stalls, change methods or attack the opposite direction. Include
all retained arguments in full. The referees will see only the new manuscript."""
)


def partial_fields(text, *, flexible=True):
    """Parse working notes only. Never edit the manuscript or infer a missing field."""
    heading = r"(?m)^(BEST|DERIVATION|GAP|TEST):[ \t]*"
    if flexible:
        # Strip only a complete, formatting-only article shell. In particular, never
        # discard a preamble containing mathematical assumptions or macro definitions.
        wrapper = re.fullmatch(
            r"\s*\\documentclass(?:\[[\w, =.-]*\])?\{article\}\s*"
            r"(?:(?:\\usepackage(?:\[[\w, =.-]*\])?\{[\w, -]+\}"
            r"|\\newtheorem\*?\{\w+\}(?:\[\w+\])?\{[\w -]+\}(?:\[\w+\])?)\s*)*"
            r"\\begin\{document\}\s*(.*?)\s*\\end\{document\}\s*",
            text,
            re.DOTALL,
        )
        if wrapper:
            text = wrapper[1]
        heading = r"(?m)^(BEST|DERIVATION|GAP|TEST)(?::[ \t]*|[ \t]*\r?$)"
    fields = re.split(heading, text)
    if fields[0].strip() or fields[1::2] != ["BEST", "DERIVATION", "GAP", "TEST"]:
        return {}
    result = dict(zip(fields[1::2], (v.strip() for v in fields[2::2]), strict=True))
    return result if all(result.values()) else {}


def eligible(result, problem):
    intent = result.get("intent")
    return (
        intent in ("proof", "disproof")
        and result.get("status") == "candidate_" + intent
        and result.get("closed") is True
        and result.get("independent_pair") is True
        and result.get("review_scope") == "completeness"
        and len(result.get("review", [])) == 2
        and bool(result.get("text", "").strip())
        and result.get("sha256") == digest(result["text"])
        and gate(
            problem, result["text"], [Review.model_validate(r) for r in result["review"]], set()
        )
    )


def policy(*, legacy=False):
    prompts = {
        "protocol": 2,
        "author": SOLVE,
        "repair": REVISE,
        "versions": 3,
        "strategy": BASE_POLICY
        + RAILS
        + """
Seek a complete proof or construction. Work backwards from the exact conclusion.
Derive the bottleneck first, check edge cases, then connect it to the hypotheses.
If stuck, pass on the strongest proved implication and its precise missing premise.""",
        "skeptic": BASE_POLICY
        + RAILS
        + """
Independently try to refute the exact statement. Search small and extremal cases,
test quantifiers, then construct and verify a witness. If the claim survives, turn
the failed counterexample into a proof by identifying the invariant that stopped it.""",
        "breakthrough": BASE_POLICY
        + RAILS
        + """
Solve the first unresolved inference in the manuscript. Use the reviewer tests.
Find a different argument, invariant, extremal example or explicit counterexample.
Do the mathematics now. Supply checkable derivations for the author, with any
remaining dependency marked. Do not give a review or a research plan.""",
    }
    if legacy:
        del prompts["protocol"]
        for role in ("author", "repair", "strategy", "skeptic", "breakthrough"):
            prompts[role] = prompts[role].replace(RAILS, "").replace(SYNTHESIS, "")
    return prompts


def configure(m):
    """Budget two routes, draft, three review pairs, two rescues, two rewrites and explanation."""
    if "solution" in m:
        return
    m.update(solution=policy(), adaptive_context=True)
    m["limits"]["calls"] += 5
    m["limits"]["input"] = max(96000, m["limits"]["input"])


def focus(m):
    """Freeze concise new instructions without changing a historical prompt digest."""
    m["review_format"] = 2
    m["review_guidance"] = (
        "\nCheck a suspected mistake against the definitions before objecting. "
        "On PASS the entire finding line must be exactly FINDING: NONE. "
        "Put explanations in CRUX and concrete tests in TEST. "
        "On disagreement give the first false or unsupported inference and an explicit check."
    )
    p = m["solution"]
    p["repair"] += (
        "\nA report can be wrong. Recompute the disputed step from the hypotheses. "
        "If the objection is mistaken, make that inference explicit and preserve the valid argument. "
        "Do not add a second exposition or discuss review history."
    )
    p["author"] += (
        "\nChoose the method freely. Keep one complete argument and discard redundant variants. "
        "If a convention changes the answer, handle both readings explicitly. "
        "In partial work isolate one missing implication. Never create a list of projects."
    )
    if m["kind"] == "pilot":
        return  # Frozen v11 prompt set.
    # Scratch work has no manuscript or review schema. Only the author needs it.
    for role in ("strategy", "skeptic", "breakthrough"):
        p[role] = p[role].replace(RAILS, "\n")
    p["skeptic"] += (
        "\nLook for an unstated restriction that changes the answer. Test a legal case "
        "outside the usual convention. When it matters, solve both interpretations."
    )
