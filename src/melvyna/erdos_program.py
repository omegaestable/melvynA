"""Curated Erdős 200 propositions. No journal, private transcript or model verdict is a proof."""

from .council import ERDOS_200
from .research_memory import SEED, SOURCES

WEIGHTED_NORMALIZATION = (
    "Candidate weighted transfer. I_p records a hit, u_p=(k-1)/p, "
    "g_p=(u_p-I_p)/(1-u_p), g_D=prod_{p|D}g_p, A_D=sum_{m=1}^B g_D(m). "
)

HISTORY = "58d59549596148f9"
MANIFEST = "4d9c6bf64e46670f6c85b58020e39fb23f2de10d20d2a246a95a386ff1c7bd7d"
RECEIPT = "479e6a783baff6694926e34e29bdcb8d5e30328d16403133fb91d604f196c935"

AUDITS = {
    "near_k": "6c8246d7079d4d14",
    "backbone": "c5a3a966cfcc4ba2",
    "density": "f87c958efd954fef",
    "period_barrier": "a73328e6c7ea41dd",
}

# Supervisor annotations for four historical proposals. Keys bind both the
# original receipt and the entire task, including its exact acceptance test.
# Necessity is relative to the route in parent_gap, never to the root theorem.
ROUTING_V1 = {
    "30a11be5cc5802827c935a4e1e0f1e98361be609b3e1c2b4f5bd8d33b8720bd3": {
        "parent_gap": "The slab estimate still permits exceptional unit classes at B=1.",
        "implication": "A product in the required slab forces a composite at step Q. "
        "An uncovered unit need not be a surviving prime endpoint.",
        "necessity": "sufficient",
        "distinct_from": "Every unit in each bin is stronger than a bound on the number missed.",
    },
    "30ca8fef97f4f69a9c3e691874d1045c03a7aae9293ebd168e480ebbe84c72df": {
        "parent_gap": "Bound the signed error for the restricted step-Q endpoint filter.",
        "implication": "With the other tails proved, a loss below log(3)-1 excludes a survivor "
        "in the specified interval only.",
        "necessity": "sufficient",
        "distinct_from": "Requires cancellation between supports after frequency grouping.",
    },
    "ab8a4dbc1702c4993cf4370a48a4385271fdf3ad89c529f1134efef9e46d6d8e": {
        "parent_gap": "Can the proposed smooth majorant exclude all rough integers in its core?",
        "implication": "An unbounded family contradicts that exclusion. Check the weight and "
        "tail estimates before drawing a conclusion about the signed bound.",
        "necessity": "sufficient",
        "distinct_from": "Tests the enlarged integer domain, including composite endpoints. "
        "Only actual prime progressions at the required height refute the root.",
    },
    "be6a50e8bc15b16b5bab7d7fd8b98f6066b5707dd10cdf6151b1b60263125d87": {
        "parent_gap": "The proposed simultaneous truncation needs uniform error across B.",
        "implication": "Verify the deletion step before relying on its reduced support. "
        "The remaining signed sum still needs a separate estimate.",
        "necessity": "necessary",
        "distinct_from": "Checks the transition between degree regimes for all multipliers, "
        "not just the one-point case.",
    },
}


# Second choices for the focused agenda. These are routing judgments only.
SECONDARY = {
    "c8871fb0ab18923ce61d85991060c4acb903683b9de4479db7f219524cc8f451": {
        "parent_gap": "Distinguish m=1 from m=0 on actual B=1 endpoints.",
        "implication": "Given the pointwise approximation at both points, a gap above 3/4 "
        "excludes an all-prime step-Q tuple on that slice.",
        "necessity": "sufficient",
        "distinct_from": "This compares two multiplier values for the original filter.",
    },
    "8b40034c1274cdcea3cbee591ae157dbd98542f8efaf312c2566ad0570c2030b": {
        "parent_gap": "Can one dispense with all late primes in the dyadic argument?",
        "implication": "A prime endpoint with only late hits for unbounded k defeats that "
        "early cutoff while still having a composite term.",
        "necessity": "sufficient",
        "distinct_from": "The cutoff grows faster than any fixed power of k.",
    },
    "91a797a1d34ede510bc71428a5e2a5714e0d3fe376b520c8164669f691cc273c": {
        "parent_gap": "Bound the residual rank sum in WindowCorrelation.",
        "implication": "With the low ranks and tails controlled, a signed upper bound below "
        "the decision threshold would exclude this window.",
        "necessity": "sufficient",
        "distinct_from": "This is the k^8 rank decomposition, separate from the k^3 conductor test.",
    },
    "1c2b7e44e9bd79ae9f883e7a3e15f6e2102048601dc9af65b2e97e3e0fdf4ba1": {
        "parent_gap": "Can all prime endpoints in the stated interval be hit through k^2?",
        "implication": "A family refutes that cutoff. Excluding this interval still leaves "
        "other B=1 endpoints. The extra prescribed prime is optional.",
        "necessity": "sufficient",
        "distinct_from": "Requires prime endpoints at k^2, unlike the k^3 rough integer test.",
    },
}

# Preserve the exact original question and a specific reason to revisit it.
# A changed proposal cannot inherit a decision about an older manuscript.
DEFERRED = {
    "6b4445889926afe0f390f0202e1d0959ba0712ffbf0488d2c7c54b0a78c9dacb": "Compare the original deletion with the repaired transfer only if its stronger mass bound is used.",
    "107da344d2ce03322940af67d347e66b2a1163ce9e5505a8c5bfdd28cf168bef": "Supply the endpoint family and show how a relative floor yields the required absolute saving.",
    "56b546b38a26ab7e4f4a983456da735fa8ea0ac90890daa44c97b67a66be0a70": "Identify which unsigned aggregation survives the known resampling obstruction.",
    "a1dcd3dfc778d668795227dea036ef973c90d4e805b22b6d5bff95fcadcd8426": "Justify needing the prescribed W1 family beyond the later early-endpoint estimate.",
    "b6faa059b47e0750ca015f0f20f9b3ba4a70f19809d3eb05dfb86a6737e28694": "Give a positive-shift mechanism that distinguishes m=1 from the zero pattern before optimizing bands.",
    "25266d7a9e680078496b30d2a92b5bea47d13733ad313a5946c6854d49976036": "Identify an admissible endpoint selection for which the trace cover would meet the required loss.",
    "4e9da902bedf023f0624c6d3713a50bb93661f8b074b28b134699b625c734b96": "Pin the endpoint selection and calculate the absolute saving required from the exceptional integral.",
    "5fc0d06ef6787ff4fc6fcbcf9e71e4645562d9b08da9f8779ba438d3460d80a9": "Specify how the parity estimate outside o(K) integers would handle exceptional lengths.",
    "63da0394a0472b4bab3d86a9c7f4b9f6853c4c496ac49780b6fded04f5846e0c": "Reopen if a construction needs the prescribed small log-product range. It does not reach k^2.",
    "e993808230d05857692761c8b9307e1ca1b7bd2fe7d605a09cb46041b9f62f7c": "Compare the exact exceptional-character bracket against the scoped audit before commissioning another audit.",
}


def seed(graph):
    with graph.db:
        _seed(graph)


def _seed(graph):
    graph._add("conjecture", ERDOS_200, source="https://www.erdosproblems.com/200", status="open")
    graph._add(
        "lemma",
        "For almost every eligible d, at least half the coprime starts whose k terms "
        "avoid all primes through y have squarefree terms and O(log k) prime terms.",
        hypotheses="Fix C>1, 0<b<sqrt(C-1), H=floor(exp(Ck)), Q=primorial through k, "
        "Q|d, 0<d<=H/(2k), H/4<n<=H/2, y=k exp(b sqrt(log k)).",
        source="docs/erdos-200-rough-steps.md",
        manuscript_sha256="9e4446cf0b68513869d80c8f4c5c61dbbc818da8fdced88ddc520f653ffb76fb",
        gap="Exceptional starts and steps remain. Increasing y to k^(1+epsilon) "
        "overwhelms the absolute coefficient bound.",
        experiment="examples/erdos200/polynomial-cutoff.md",
    )
    slab = graph._add(
        "lemma",
        "For Q=primorial through k, X=(k-1)Q and J=[aX,(a+0.8)X], at most "
        "Q exp(-(1/2-o(1)) k loglog k/log k) units mod Q have no representative "
        "uw in J with 2<=u<=k^8 and w>=2 integers.",
        hypotheses="Uniform for 0.15<=a<=1.15 as k tends to infinity. Exceptions remain.",
        source="docs/erdos-200-slab.md#0d1127da3c7a4977",
        manuscript_sha256="cc13938e7ea09b8f0708a6ecb160855d5c4a043b41982d11c5ef148f7ce3189f",
        status="blind-reviewed",
    )
    endpoint = "docs/erdos-200-prime-endpoint.md"
    scope = graph._add("definition", SEED["slice"], source=endpoint)
    transfer = graph._add(
        "equivalence",
        "For each fixed C>1 eventually exclude all prime M<=exp(Ck) with T>=1. "
        "To pass from long progressions retain the final k terms and absorb shortening "
        "by increasing C. An averaged endpoint estimate does not imply this.",
        source=endpoint + "#7d7c4af9d5c24ed5",
        dependencies=[scope],
        status="disputed",
        gap="Audit the transfer separately from the unproved discrepancy bound.",
    )
    partial = {}
    for name, statement in SEED["checked_partial_results_not_formal"].items():
        partial[name] = graph._add(
            "barrier" if name == "period_barrier" else "lemma",
            statement,
            dependencies=[scope],
            source=SOURCES[name] + "#" + AUDITS[name],
            status="blind-reviewed",
        )
    graph._add(
        "obligation",
        "Exclude surviving lifts of uncovered units for B=1",
        dependencies=[scope, slab, partial["density"]],
        source="docs/erdos-200-campaign-audit.md",
        gap="Both exceptional sets may be nonempty. Rule out a common admissible prime endpoint.",
        status="open",
    )
    graph._add(
        "question",
        "Can short differences be excluded by combining CRT hits and the divisor backbone?",
        dependencies=[scope, partial["near_k"], partial["backbone"]],
        source=endpoint,
        gap="Establish joint coverage or give a surviving example.",
        status="open",
    )
    graph._add(
        "question",
        "Audit both implications of the endpoint reduction independently of discrepancy",
        source="docs/erdos-200-campaign-audit.md",
        dependencies=[scope],
        gap="Check terminal shortening for every fixed C and every positive B. Review the transfer separately.",
        review_target=transfer,
        status="open",
    )
    low = graph._add(
        "lemma",
        "For the CRT product of local indicators with k-1 zeros each at primes p>k, "
        "the sum of absolute interval contributions of exact nonempty Fourier supports "
        "with conductor q<=B is at most O(Delta (1+log B) B^3)=o(1).",
        hypotheses="1<=B<=exp(Dk), D fixed. Product density Delta has "
        "log Delta<=-(1+o(1)) k log k uniformly.",
        source="docs/erdos-200-low-conductor.md#9d9d50b3e5a84191",
        status="blind-reviewed",
    )
    for statement, source in zip(
        SEED["failed_routes"],
        (SOURCES["near_k"], SOURCES["backbone"], SOURCES["failed_routes"]),
        strict=True,
    ):
        graph._add("counterexample", statement, source=source, dependencies=[scope])
    graph._add(
        "obligation",
        SEED["open"],
        source=SOURCES["postdoc_receipt"],
        dependencies=[scope, low],
        status="open",
        gap=SEED["prior_advice_unverified"]["Kimi"],
    )
    # A portable specification, also usable in a fresh checkout without the private journal.
    reduction = graph._add(
        "reduction",
        WEIGHTED_NORMALIZATION + "Seek hit-independent c_D with |sum_D c_D A_D-T|<=0.01, "
        "Ck<log D<<k^(3/2)sqrt(s), omega(D)<<k sqrt(s/L).",
        hypotheses="Fixed C>1, M<=exp(Ck), L=log k, s=log(100B), D squarefree over "
        "k<p<=y. On each m the hit budget is sum I_p log p<=Ck^2.",
        dependencies=[scope],
        source=HISTORY + "/consult#" + RECEIPT,
        gap="Correctness and novelty unestablished. Audit before reuse.",
    )
    for title, test in (
        (
            "Discrete polynomial approximation",
            (
                "For d=ceil(10s) check W(0)=1, "
                "|W(h)|<=exp(-d) on integers 1..R, degree and log l1 norm of W(Rx) "
                "O(sqrt(Rd)). Check both regimes R<=2d and R>2d."
            ),
        ),
        (
            "Conductor and support cutoffs",
            (
                "Prove deletion of low supports leaves log D>Ck. "
                "Check conditional coefficient extraction, tails beyond R and the transition "
                "s=k/L for fixed arbitrarily large block count J. Recompute both upper cutoffs."
            ),
        ),
        (
            "Absolute weighted mass",
            (
                "After multilinearization, bound sum_D |c_D g_D| by "
                "exp(O(k sqrt(s/L))) pointwise. Check repeated indices and block multiplication."
            ),
        ),
        (
            "Normalization and uniformity",
            (
                "Distinguish integral T from T/Delta. Sum "
                "pointwise error 1/(100B) over positive m. Track constants uniformly in B."
            ),
        ),
        (
            "Weighted signed correlation",
            (
                "Show sum_D c_D A_D<1/2 for every sufficiently "
                "large admissible endpoint. The all-zero hit pattern defeats budget-only bounds."
            ),
        ),
        (
            "Separate B=1 theorem",
            (
                "Seek F(0)-F(1)>3/4 for F=sum_D c_D g_D on actual "
                "endpoints, including those with no hit below exp(2a L^2). Compare Sol's audit."
            ),
        ),
        (
            "Transfer to L(N)",
            (
                "Verify shortening, positivity and all fixed C. Explain "
                "why the B=1 regime alone leaves a gap."
            ),
        ),
    ):
        graph._add(
            "question",
            title,
            gap=test,
            source=HISTORY + "/consult",
            dependencies=[reduction],
            status="open",
        )
    graph._add(
        "question",
        "Independent alternative",
        dependencies=[scope],
        gap="Exploit the common positive shift in a non-Fourier construction. "
        "Give a quantitative bound or an actual endpoint counterfamily.",
        source=endpoint,
        status="open",
    )
