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


def seed(graph):
    with graph.db:
        _seed(graph)


def _seed(graph):
    graph._add("conjecture", ERDOS_200, source="https://www.erdosproblems.com/200", status="open")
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
