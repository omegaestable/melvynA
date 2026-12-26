"""One mathematical objective for research, joint campaigns and controls."""

from .domain import Review, gate
from .roles import BASE_POLICY
from .storage import digest

SOLVE = (
    BASE_POLICY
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


def policy():
    return {
        "author": SOLVE,
        "repair": REVISE,
        "versions": 3,
        "strategy": BASE_POLICY
        + """
Seek a complete proof or construction. Work backwards from the exact conclusion.
Derive the bottleneck first, check edge cases, then connect it to the hypotheses.
If stuck, pass on the strongest proved implication and its precise missing premise.""",
        "skeptic": BASE_POLICY
        + """
Independently try to refute the exact statement. Search small and extremal cases,
test quantifiers, then construct and verify a witness. If the claim survives, turn
the failed counterexample into a proof by identifying the invariant that stopped it.""",
        "breakthrough": BASE_POLICY
        + """
Solve the first unresolved inference in the manuscript. Use the reviewer tests.
Find a different argument, invariant, extremal example or explicit counterexample.
Do the mathematics now. Supply checkable derivations for the author, with any
remaining dependency marked. Do not give a review or a research plan.""",
    }


def configure(m):
    """Budget two routes, draft, three review pairs, two rescues, two rewrites and explanation."""
    if "solution" in m:
        return
    m.update(solution=policy(), adaptive_context=True)
    m["limits"]["calls"] += 5
    m["limits"]["input"] = max(96000, m["limits"]["input"])
