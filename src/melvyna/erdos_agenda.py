"""Proof priorities for new focused councils. Historical manifests keep their own policy."""

from .storage import digest

REFERENCE = "docs/erdos-200-signed.md"
STARTS = (
    "Fix C>1, H=floor(exp(Ck)), Q=primorial through k. "
    "For EACH d divisible by Q, 1<=d<=H/(2(k-1)), take integer starts "
    "z<n<=H-(k-1)d. For primes p<=z let I_p(n) indicate a hit on "
    "n+jd, 0<=j<k, v_p=1/p if p|d else k/p. Put delta=prod(1-v_p), "
    "g_p=(v_p-I_p)/(1-v_p), g_D=prod_{p|D}g_p for squarefree supports. "
    "The exact count avoiding all hits divided by H delta is sum_D U_D, "
    "U_D=sum_n g_D(n)/H, D|prod_{p<=z}p. For D>1 complete periods vanish, "
    "and one remainder costs at most D prod_{p|D}(2v_p)/H by CRT. "
    "Bound sum_{D<=Y} prod(2v_p) by Y^t prod_p(1+2v_p p^(-t)), "
    "t=3 loglog k/log k. Extra prime factors of d cost o(k) in log delta. "
)
EXACT = (
    STARTS + "Use z=sqrt(H). Avoidance is exactly primality since n>z. "
    "Uniformly log delta=-k(log k-loglog k+log(C/2)+o(1)) by Mertens, "
    "bounding the O(k/log k) nearest primes by distinct distances from k. "
    "Set W=k log k and Y=exp(.5W). The low absolute sum is <=exp((.5+o(1))W) "
    "while one survivor costs exp((1+o(1))W). To transfer a counterfamily, "
    "keep the last k=floor(length/2) terms ending at M, pass to log M/k -> c "
    "finite and >=2, then fix c<C<2c. Eventually M/2>sqrt(H) and M<H/2. "
    "Do not enlarge C arbitrarily for this cutoff."
)
UNIFORM = (
    STARTS + "Use z=k^A, A=exp(C+1). Uniformly log delta=-(C+1+o(1))k. "
    "For Y=exp((C+.1)k) the Rankin bound is exp(o(k)). Thus the low part "
    "including D=1 costs exp((.1+o(1))k). One survivor costs exp((1+o(1))k)."
)
GUARDS = (
    "Check these inputs. For p|d the hit count is ONE. For p>k not dividing d "
    "there are p-k allowed classes. For D<=B^(1-eps), B/D>=B^eps. "
    "k^1.6 log k=o(k^2) and exp(O(k/log k)-k^.6) need not decay. "
    "For prime endpoints B=1, surviving early primes through 2.02k can still "
    "leave exponentially many endpoints. Do not assume a theorem through 2.05k. "
    "An exceptional fraction exp(-o(k)) cannot by itself exclude a single point. "
    "Height padding with arbitrary larger C applies only for a polynomial cutoff. "
    "For sqrt(H) choose c<C<2c after taking a convergent height subsequence. "
    "Keep the fixed-d start expansion separate from the positive-multiplier filter "
    "and the smooth endpoint window. Never transfer coefficients between them."
)
HIGH = (
    "exact-prime-tail",
    EXACT,
    (
        "Prove sum_{D>Y} U_D<=exp(.75W) uniformly for every fixed C>1, or construct "
        "an infinite violating family. Seek a separate estimate on combined signed "
        "deficits for successive prime ranges. The telescoping identity alone is circular."
    ),
    REFERENCE,
)
ROUGH = (
    "uniform-high-support",
    UNIFORM,
    (
        "Bound the signed sum over log D>(C+.1)k from above by exp(.5k) uniformly in d. "
        "Give an independent estimate mixing supports or disprove the rough claim by an "
        "unbounded family. Rewriting the exact count or proving the low bound is no gain."
    ),
    REFERENCE,
)
PACKETS = (
    "mixed-supports",
    UNIFORM,
    (
        "Group terms by their largest prime factor. Sum smaller supports WITH signs before "
        "estimating. Obtain a total upper bound below exp(.8k), or exhibit a quantitative "
        "obstruction to that grouping. Control incomplete periods and all signs."
    ),
    REFERENCE,
)
HOSTILE = (
    "exceptional-steps",
    UNIFORM,
    (
        "Test the proposed uniform rough exclusion on steps containing extra primes just above k. "
        "Construct survivors for unbounded k or derive a restriction on such d beyond the local "
        "density calculation. A rough witness only obstructs this route."
    ),
    REFERENCE,
)
PIVOT = (
    "independent-rigidity",
    "Fix C>1. Suppose k primes n+jd for 0<=j<k lie below exp(Ck).",
    (
        "Exploit a simultaneous arithmetic constraint beyond residue avoidance. Deduce a "
        "contradiction or prove an explicit new restriction on n,d with its remaining loss."
    ),
    "docs/erdos-200-target.md",
)

# Both author families get each mode. Four slots first consume vetted Professor work.
CYCLE = (
    "solve",
    "solve",
    "challenge",
    "explore",
    "solve",
    "challenge",
    "solve",
    "solve",
    "explore",
    "solve",
)
ASSIGN = (1, 2, 5, 6)
MODES = {
    "solve": "Close the assigned implication. Track the last numerical loss explicitly.",
    "challenge": "Attack the strongest unproved premise. Repair it if the attack succeeds.",
    "explore": "Try an independent mechanism. Derive a proposition before proposing any follow-up.",
}
ROLES = {
    "postdoc_seed": "Attack the hardest mathematical step independently. Give the decisive calculation first.",
    "analyst": "Derive a quantitative inequality at the needed scale. Identify every uniformity cost.",
    "skeptic": "Recompute the analyst's weakest step. Give a witness or a corrected bound and its proof.",
    "literature": "Apply one precisely identified theorem with all parameters. If unavailable prove a substitute. Never invent a citation.",
    "lemma_prover": "Prove the missing implication from minimal hypotheses. Track the exceptional set.",
    "hypothesis_auditor": "Construct a hostile simultaneous witness or prove why it violates a named hypothesis.",
    "postdoc_builder": "Complete the first unsupported Kimi step. Give a proof or the exact failed inequality.",
    "postdoc_tester": "Independently try to break the Kimi step. Show the arithmetic, then repair the step.",
}
AUTHOR = """
Resolve the priority acceptance test before extending to the root. Recompute disputed
steps. For partial work put one line inside DERIVATION beginning DELTA: followed by
PROOF, REFUTATION, REDUCTION or REPEAT and a reason identifying the actual change.
Use REPEAT for the supplied floor, another example of a known failure or a renamed
equivalence. Give one discriminating TEST for the existing GAP. Never list new tasks.
"""


def plan(m):
    index = m["swarm"]["index"]
    mode = CYCLE[index % len(CYCLE)]
    m.update(math_protocol=2, math_mode=mode, math_roles=ROLES)
    m["swarm"]["track"] = mode
    for job in m["jobs"]:
        job["group"] = mode
    return index % len(CYCLE) in ASSIGN


def obstruction(log, notes):
    """Pair a returned Kimi attempt with its own tested response, in frozen team order."""
    from .packets import extract
    from .providers import ROSTER
    from .theory import duplicate

    def fields(text):
        spans = extract(text, "", "", "")["fields"]
        values = {f["label"]: f["value"].strip() for f in spans}
        if "REPEATS" in values or sum(f["label"] == "GAP" for f in spans) != 1:
            return {}
        if any(len(values.get(k, "")) < 10 for k in ("DERIVATION", "FAILURE", "TEST")):
            return {}
        return values

    for job in log.manifest["jobs"]:
        slot = job["id"] + "/postdoc"
        row = log.call(slot)
        if not row or row["status"] != "ok" or row["model"] != ROSTER["kimi"]:
            continue
        reply = log.get(row["receipt"])
        kimi = fields(reply["text"])
        gap = kimi.get("GAP", "")
        if reply["actual"] != ROSTER["kimi"] or not 20 <= len(gap) <= 2000:
            continue
        for ref in (slot + "_builder", slot + "_tester"):
            check = fields(notes.get(ref, {}).get("text", ""))
            if not check or any(duplicate(kimi[k], check[k]) for k in ("DERIVATION", "FAILURE")):
                continue
            scope = job["research_memory"]["obligation"]
            return {
                "question": gap,
                "definitions": scope["definitions"] + "\nPriority test: " + scope["acceptance"],
                "established_inputs": job["research_memory"]["established"]["proof"],
                "attempts": {slot: kimi["FAILURE"], ref: check["FAILURE"]},
                "countertest": check["TEST"],
                "independent_diagnosis": (
                    "Recheck both failures against the mathematical notes. Determine whether "
                    "the stated gap still blocks the priority test. Decline escalation on "
                    "routine work, a solved step, redundant attempts or an available alternative."
                ),
            }
    return {}


def goal(m, state):
    from .packets import BACKLOG, SIGNED

    opening = state.get("opening_evidence", {}).get("proof_packet")
    index = m["swarm"]["index"]
    if index == 0 and opening:
        return (
            "opening-crux",
            opening["open_implication"],
            opening["test"],
            opening["candidate"]["source_sha256"],
        )
    options = {
        "solve": (HIGH, SIGNED, ROUGH, PACKETS, BACKLOG[1]),
        "challenge": (HOSTILE, BACKLOG[0]),
        "explore": (PIVOT, BACKLOG[2]),
    }[m["math_mode"]]
    ledger = state.get("obligations", {})

    def priority(entry):
        key = entry[0]
        row = ledger.get(key, {})
        return (
            row.get("visits", 0) + len(row.get("operational_failures", {})),
            len(state.get("prior_visits", {}).get(key, ())),
        )

    return min(options, key=priority)


def focus(m, key, team, visits):
    from .swarm import LENSES

    direction = (
        "Derive the key inequality and prove the transfer."
        if team == "constructive"
        else "Try to falsify the proposed step under its full hypotheses, then derive a replacement."
    )
    lens = LENSES[(visits * 2 + int(team == "adversarial")) % len(LENSES)]
    return f"{MODES[m['math_mode']]} Work on {key}. {direction} {lens}"


def proof_key(fields):
    """Ignore reporting metadata, preserving mathematical signs, case and order."""
    import re

    text = re.sub(r"(?m)^(?:DELTA:|STRENGTH:|TASK [^:]+:)[^\n]*$", "", fields["DERIVATION"])
    return digest([fields["BEST"].strip(), " ".join(text.split())])


def delta(result, previous=()):
    import re

    from .solution import partial_fields

    if result.get("intent") != "partial":
        return "complete_draft" if result.get("intent") in ("proof", "disproof") else "missing"
    fields = partial_fields(result.get("text", ""))
    if not fields:
        return "unclassified"
    if fields["BEST"].upper() == "NONE" or proof_key(fields) in previous:
        return "repeat"
    changes = re.findall(
        r"(?m)^DELTA: (PROOF|REFUTATION|REDUCTION|REPEAT)\s+\S", fields["DERIVATION"]
    )
    return changes[0].lower() if len(changes) == 1 else "unclassified"


def summary(log):
    m = log.manifest
    name = m["jobs"][0]["id"]
    result = log.result("result/" + name) or {}
    local = log.result("lemma/" + name) or {}
    return {
        "mode": m["math_mode"],
        "obligation": m["obligation"],
        "author_claim": delta(result, m["previous_proofs"]),
        "lemma_pass": bool(
            local.get("standalone_pass") and local.get("parent") == digest(result.get("text", ""))
        ),
    }
