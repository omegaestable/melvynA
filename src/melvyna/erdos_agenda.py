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

GROUPING = (
    "Fixed-step test only, z=sqrt(H). Summing over primes A then taking absolute values "
    "by support G outside A beats exp(.75W) on the high tail iff A alone hits every "
    "start. If A misses n0, set t_p=1 except on its hits, where t_p=-min(b,1/b), "
    "b=v_p/(1-v_p). Then 1+t_p g_p>=0, t_p=1 on A. Testing grouped sums against "
    "prod_{p in G}t_p gives >=1/(H delta) times prod_{hits}min(1,1/b) >=exp(W-o(W)) "
    "before subtracting the low part (only k<p<2k cost, use distinct p-k and PNT). "
    "If A covers, each full group is zero. Check before use. This does not lower-bound "
    "the untwisted sum. Seek an estimate coupling different outside supports."
)
CROSS = (
    "cross-support-cancellation",
    EXACT + " " + GROUPING,
    (
        "Find a signed inequality coupling supports that the missed-start twist separates. "
        "Quantify the saving after untwisting, including all error terms, or break that "
        "inequality on actual arithmetic data. A larger grouping alone earns no credit."
    ),
    "docs/erdos-200-grouping.md",
)
PRIORITIES = (HIGH[0], PIVOT[0], CROSS[0])
SPARSE_HITS = (
    "Host extension of Sol's hit budget, docs/erdos-200-sparse-hits.md. Fixed-step "
    "exact test only. Recheck before use. Write L=log k, l=log L, a=min(1,C/2), "
    "s>0 fixed, B=2kL+(log C-C-2-2log 2-2s)k, "
    "r=floor(k-(C+1+log(2a/C)-a+s)k/L), h=#distinct hit primes. "
    "The product budget sum_hit log p<=Ck^2 gives h<=(C/2+o(1))k^2/L. "
    "For Y=k^(u+o(1)), u>1, count m=floor(log H/log Y) subsets of hits "
    "(subsets of size m). CRT bounds the fraction with M=k^(2+o(1)) hits through "
    "Y by 2(sum_{p<=Y}v_p/(M-m+1))^m<=exp((-C/u+o(1))k). Thus h>=x k^2/L "
    "costs exp((-x+o(1))k) by u decreasing to C/x. Average the elementary "
    "symmetric sum through r on a fine mesh, maximizing log x-x at a. For "
    "log D<=B use Rankin t=1/2-(l-log(C)/2)/(2L). The hit weight sum p^-t "
    "is <=(1+o(1))k by filling primes through Ck^2 first. Only exp((-C/2+o(1))k) "
    "of starts have k^2/L^6 hits through k^2 L^8. Else use t-C/L for o(k) hit "
    "weight. Hence H delta times the absolute sum discarded by either cutoff "
    "is <=exp(-sk/2). Work on the remaining SIGNED H delta sum over log D>B AND "
    "omega(D)>r. Need <=1/2 uniformly. Improving the cutoffs again alone cannot "
    "exclude even one survivor. Show what changes on the untranslated interval "
    "when a putative survivor has no hits. Test the proposed inequality against "
    "the missed-start twist. Do not transfer this to the weighted filter."
)
TWO_SUMS = (
    "Exact product only, docs/erdos-200-two-sums.md. Recheck this host test. Choose a CRT class "
    "avoiding each v_p>1/2. Its modulus is <=exp((1+o(1))k), so averaging hits over that "
    "class at k^3<p<=exp(k/log k) gives a start n0 with >=(1-o(1))W hits. Set T to ALL "
    "its hits. Split any retained signed sum into E and O by parity of the number of "
    "primes shared by D and T. If discarded absolute mass in H delta units is <=1, "
    "then E-O>=2^|T| prod_T(1-v_p)-1>=exp((log 2-o(1))W). Flip g_p on T, all factors "
    "remain nonnegative, and keep n0. Yet |E+O|<=H+1. This already forces very strong "
    "relative cancellation. Identify an arithmetic constraint on E+O at unit scale "
    "that fails for the twist. A sign-insensitive inequality cannot suffice."
)
SCREENED_GRID = (
    "Latest partial result, docs/erdos-200-screened-starts.md. The discrete grid lemma "
    "passed two blind reviews. The arithmetic estimate is open. For H=floor(exp(3k)), "
    "Q=product of primes <=k, retain integers sqrt(H)<n<=H-(k-1)Q whose k terms n+iQ "
    "(0<=i<k) avoid prime factors <=H^(1/3). Let b_j count retained starts with j distinct "
    "prime divisors of the product in (H^(1/3),sqrt(H)]. Each term has at most two factors, "
    "so j<=M=2k. b_0 counts prime progressions on this slice. For m=floor(k/2) and "
    "lambda=min sum b_j P(j)^2 over real polynomials of degree <=m with P(0)=1, "
    "0<=lambda-b_0<=B*rho/(1-rho), B=max_{1<=j<=M} b_j, "
    "rho=product_{r=0}^m (M-r)/(M+r+1)=exp((-0.1263357696...+o(1))k). "
    "Use the unweighted minimizer on 1,...,M. Its squared norm is rho/(1-rho) by "
    "the rank-one Gram determinant ratio on M versus M+1 consecutive nodes. "
    "Try to bound the actual positive bins below this exponential threshold with a fixed "
    "margin or exploit their distribution directly. Even then b_0 needs independent control. "
    "Failure of this certificate does not imply a prime progression. Extend to other steps "
    "and heights or bypass this route to solve the original problem."
)
SPARSE_TARGET = (
    HIGH[0],
    EXACT + " " + SPARSE_HITS + " " + TWO_SUMS,
    (
        "For some fixed s>0 and every fixed C>1, prove H delta times the signed sum on "
        "log D>B AND omega(D)>r is <=1/2 uniformly in d for large k, or give an unbounded "
        "violating family for one C. Address exceptional steps and the full transfer. "
        "A further absolute truncation alone leaves this test open."
    ),
    "docs/erdos-200-sparse-hits.md",
)
ENDPOINT_TEST = (
    "Restricted k^3 filter only. Recheck the following proposed obstruction, then attack "
    "the actual signed sum. Mix p<=k, a set E of larger primes of product <=exp((1-eta)k) "
    "and a disjoint V in (2k,k^3] with mu=sum_{p in V} k/p<=eta*k/(100 log k), 0<eta<1 fixed. "
    "An allowed CRT class for E and odd Bonferroni through l<=eta*k/(8 log k) maximal odd "
    "leave a missed integer in (5X/4,3X/2). The factorial tail is <=(e/10)^(l+1)/.9, "
    "which is o(exp(-2mu)) but need not be exp(-Omega(k)). For each of its hit primes "
    "test centered factors with t=-min(v/(1-v),(1-v)/v). This can obstruct a bound on "
    "grouped absolute mass only. Verify polynomial approximation on unions of patterns "
    "and frequency tails. Show which signed step fails under this twist. A missed integer "
    "may be composite. Do not substitute the exact-product coefficients."
)
ATTRIBUTION = """
Use USES for ingredients borrowed from earlier notes. Reserve REPEATS for a wholly
repeated contribution. Distinguish the two attempted methods and why each failed.
"""

# Both families get each mode. ASSIGN retains the older four-slot rotation.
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
    if m.get("expert_protocol"):
        return mode == "challenge"
    return index % len(CYCLE) in ASSIGN


def reports_repeat(text):
    """A source credit with an explicit extension still needs the fresh Kimi check."""
    import re

    from .packets import extract

    repeats = [
        f["value"].strip() for f in extract(text, "", "", "")["fields"] if f["label"] == "REPEATS"
    ]
    return any(
        not re.match(r"(?i)^none\b", value)
        and not re.search(
            r"(?i)(?:^|[.;]\s+)(?:added here (?:is|are)|the new part is|new contribution:)"
            r"\s+(?!(?:none|nothing)\b)\S",
            value,
        )
        for value in repeats
    )


def obstruction(log, notes, *, exclude=(), question=None):
    """Pair a returned Kimi attempt with its own tested response, in frozen team order."""
    from .packets import extract
    from .providers import ROSTER
    from .theory import duplicate

    def fields(text):
        spans = extract(text, "", "", "")["fields"]
        values = {f["label"]: f["value"].strip() for f in spans}
        repeat = (
            reports_repeat(text) if log.manifest.get("expert_protocol") else "REPEATS" in values
        )
        if repeat or sum(f["label"] == "GAP" for f in spans) != 1:
            return {}
        if any(len(values.get(k, "")) < 10 for k in ("DERIVATION", "FAILURE", "TEST")):
            return {}
        return values

    for job in log.manifest["jobs"]:
        slot = job["id"] + "/postdoc"
        row = log.call(slot)
        if (
            not row
            or row["status"] != "ok"
            or row["model"] != ROSTER["kimi"]
            or row["role"] != "postdoc"
        ):
            continue
        reply = log.get(row["receipt"])
        kimi = fields(reply["text"])
        gap = kimi.get("GAP", "")
        if reply["actual"] != ROSTER["kimi"] or not 20 <= len(gap) <= 2000:
            continue
        if (question is not None and gap != question) or any(duplicate(gap, q) for q in exclude):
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
    if m.get("expert_protocol"):
        high = SPARSE_TARGET if m.get("expert_protocol") == 2 else HIGH
        if m.get("expert_protocol") == 2:
            # Apply a fresh Sol test once, on the route it actually concerns.
            tried = {r.get("advice_source") for r in state["runs"]}
            tried.update(state.get("prior_advice_tests", ()))
            for key, advice in reversed(list(state.get("sol_advice", {}).items())):
                if advice["source"] not in tried and key in PRIORITIES:
                    m["advice_source"] = advice["source"]
                    return next(p for p in (high, PIVOT, CROSS) if p[0] == key)
        position = index % len(CYCLE)
        if CYCLE[position] == "challenge":
            return CROSS
        if position in (3, 6, 8, 9):
            return PIVOT
        return high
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
    if m.get("closure_first"):
        return (
            f"Work on {key}. {direction} Choose your own method. Change a failed premise or test."
        )
    lens = LENSES[(visits * 2 + int(team == "adversarial")) % len(LENSES)]
    return f"{MODES[m['math_mode']]} Work on {key}. {direction} {lens}"


def proof_key(fields):
    """Ignore reporting metadata, preserving mathematical signs, case and order."""
    import re

    text = re.sub(r"(?m)^(?:DELTA:|STRENGTH:|TASK [^:]+:)[^\n]*$", "", fields["DERIVATION"])
    return digest([fields["BEST"].strip(), " ".join(text.split())])


def delta(result, previous=(), *, flexible=True):
    import re

    from .solution import partial_fields

    if result.get("intent") != "partial":
        return "complete_draft" if result.get("intent") in ("proof", "disproof") else "missing"
    fields = partial_fields(result.get("text", ""), flexible=flexible)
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
        "author_claim": delta(
            result, m["previous_proofs"], flexible=bool(m.get("expert_protocol"))
        ),
        "lemma_pass": bool(
            local.get("standalone_pass") and local.get("parent") == digest(result.get("text", ""))
        ),
    }
