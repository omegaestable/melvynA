"""Small, source-addressable handoffs for paired campaigns."""

import re

from .research_memory import SEED
from .storage import digest, encode

LABEL = re.compile(
    r"(?m)^(?:\*\*)?(CLAIM|USES|HYPOTHESES|DERIVATION|FAILURE|GAP|TEST|REPEATS|KEEP|BUILD|CORRECT)"
    r"(?:\*\*)?:(?:\*\*)?[ \t]*|^#{1,6} (KEEP|BUILD|TEST|CORRECT|GAP)[ \t]*\r?$"
)
RUN = "e94c338231c646f3"
UA = (
    "Fix A>1. Count positive (a,d) with a>m^A, a+(m-1)d<=N, p|d and p does not "
    "divide a for primes p<=m, and no p in (m,m^A] dividing any a+id (0<=i<m). "
    "S=prod_{p<=m}(p-1)/p^2 prod_{m<p<=m^A}(p-1)(p-m+1)/p^2 over primes. "
    "U_A conjectures count <= exp(o_A(m)) N^2 S/(2m) uniformly as m grows, m log m=O(N)."
)
BACKLOG = (
    (
        "finite-region",
        UA,
        "Bound the discrepancy on the actual triangle, or exhibit a family violating U_A. A full-period mean alone fails.",
        "analyst",
    ),
    (
        "crt",
        UA,
        "Derive the local densities independently and log S to o(m) for fixed A. Identify the exact exponent needed for exclusion.",
        "analyst",
    ),
    (
        "boundary",
        "Prime progression of length k with start a and positive step d. Q is the product of primes <=k.",
        "Prove Q divides d for a>k. Classify exceptions for a<=k and justify any shortening quantitatively.",
        "postdoc",
    ),
    (
        "two-prime",
        "Distinct primes p,q<=k both fail to divide d in a prime progression.",
        "Derive d dividing q-p or refute it. Give the extra lower bound on d needed for exclusion and prove its range.",
        "specialist_6",
    ),
    (
        "valuation",
        "Proposed strengthening v_p(d)>=floor(log_p k) for every prime p<=k.",
        "Check k=4, a=5, d=6, p=2 by hand before extending. Identify the faulty congruence step and prove a valid replacement.",
        "strategist",
    ),
)
SOURCES = {
    "analyst": ("panel10", "13a94376d97736cfdc7c754e01ba556dcbf71e9cf2d29269b0c3df31c18e9f0a"),
    "postdoc": ("panel09", "b3af0085b114372e417d51ae6459c6647a05cbf0eab96fb1f77117cddfbeb63e"),
    "specialist_6": ("panel09", "a1ffd1b9ab100ffdb8d52a2ab2da93be3a9e9178cc7bb1983949e7f7364fb5fd"),
    "strategist": ("panel09", "8743a52d1f4567a9066ae79c6a401813823e1cd159cfb1236d4fd794d711e5c9"),
}


def extract(text, run, slot, receipt):
    matches = list(LABEL.finditer(text))
    spans = []
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        value = text[match.end() : end].rstrip()
        if value:
            spans.append(
                {
                    "label": match[1] or match[2],
                    "start": match.end(),
                    "end": match.end() + len(value),
                    "value": value,
                    "sha256": digest(value),
                }
            )
    return {
        "run": run,
        "slot": slot,
        "receipt": receipt,
        "source_sha256": digest(text),
        "fields": spans,
    }


def compact(cards, limit=12000):
    """Keep complete fields and give the most recent evidence priority."""
    selected = {}
    seen = set()
    for key, card in reversed(list(cards.items())):
        fields = {f["label"]: f["value"] for f in card["fields"]}
        claim = fields.get("CLAIM")
        if not claim or claim in seen or fields.get("REPEATS"):
            continue
        entry = dict(source=card["source_sha256"], **fields)
        if len(encode({**selected, key: entry}).encode()) <= limit:
            selected[key] = entry
            seen.add(claim)
    return selected


def balanced(cards, limit=12000):
    """Offer each side half the space before filling any unused capacity."""
    groups = {}
    for key, card in cards.items():
        panel = card["slot"].split("/")[0]
        groups.setdefault(panel, {})[key] = card
    priority = {}
    for group in groups.values():
        for key in compact(group, limit // len(groups)):
            priority[key] = cards[key]
    rest = {k: v for k, v in cards.items() if k not in priority}
    return compact({**rest, **priority}, limit)


def admit(m, left):
    cap = m["limits"]
    seconds = min(int(left), cap["seconds"])
    reserve = sum(cap.get(k + "_seconds", 0) for k in ("review", "integration", "author", "export"))
    if seconds < reserve + 180:
        return False
    cap["seconds"] = seconds
    return True


def freeze(m, state, graph):
    index = m["swarm"]["index"]
    ledger = state.setdefault("obligations", {})
    tid = m.get("assignment")
    if tid:
        task = state["tasks"][tid]
        t = task["task"]
        key, context, test = tid, t["question"], t["expected_evidence"]
        source = task["thread"]
    else:
        options = [
            b
            for b in BACKLOG
            if ledger.get(b[0], {}).get("stale", 0) < 2
            and not ledger.get(b[0], {}).get("candidate")
        ]
        if options and (any(b[0] not in ledger for b in options) or index % 4 == 0):
            key, context, test, role = min(
                options, key=lambda b: ledger.get(b[0], {}).get("visits", 0)
            )
            panel, receipt = SOURCES[role]
            source = f"{RUN}/{panel}/{role}#{receipt}"
        else:
            available = [
                r
                for r in graph.frontier("")
                if r["kind"] in ("question", "obligation")
                and ledger.get(r["id"], {}).get("stale", 0) < 2
            ]
            if not available and options:
                key, context, test, role = options[0]
                panel, receipt = SOURCES[role]
                source = f"{RUN}/{panel}/{role}#{receipt}"
            elif not available:
                return False
            else:
                node = min(available, key=lambda r: ledger.get(r["id"], {}).get("visits", 0))
                key, context, test = node["id"], node["statement"], node["gap"]
                source = graph.get(key)["source"]
    shared = graph.packet("", limit=6000)
    comparison = state.get("synthesis", {})
    if (
        comparison.get("unverified_notes")
        and ledger.get(key, {}).get("run") == comparison["source"]
    ):
        shared["unverified_reconstructions"] = comparison
    shared.update(
        instructions=SEED["instructions"],
        slice=SEED["slice"],
        obligation={
            "id": key,
            "definitions": context,
            "acceptance": test,
            "source": source,
            "previous_gaps": ledger.get(key, {}).get("gaps", {}),
            "prior_cards": ledger.get(key, {}).get("cards", {}),
        },
    )
    if tid:
        entry = next(e for e in graph.interventions() if e["receipt"] == source)
        shared.update(active_assignment=t, previous_professor=entry["brief"])
    m["obligation"] = key
    m["corpus_sha256"] = digest(shared)
    for job, direction in zip(m["jobs"], ("prove", "disprove"), strict=True):
        job.update(
            research_memory=shared,
            isolated=False,
            focus=f"Try to {direction} the original assertion through obligation {key}. "
            "Resolve the acceptance test first. A failed route is not a disproof. "
            "If blocked, prove a reusable scoped lemma and name its first missing dependency.",
        )
    return True


def record(state, log):
    key = log.manifest.get("obligation")
    if not key:
        return
    item = state.setdefault("obligations", {}).setdefault(
        key, {"visits": 0, "stale": 0, "evidence": []}
    )
    if item.get("run") == log.id:
        return
    item.update(visits=item["visits"] + 1, run=log.id)
    fresh = False
    cards = {}
    for j in log.manifest["jobs"]:
        name = j["id"]
        result = log.result("result/" + name) or {}
        if result.get("standalone_pass") and result.get("independent_pair"):
            item["candidate"] = digest(result["text"])
        for role in (
            *j.get("specialist_roles", []),
            "independent_check",
            "postdoc_builder",
            "postdoc_tester",
            "postdoc",
        ):
            card = log.result(f"card/{name}/{role}") or {}
            fields = {f["label"]: f for f in card.get("fields", [])}
            if "GAP" in fields and role == "postdoc":
                item.setdefault("gaps", {})[j["team"]] = fields["GAP"]["value"][:700]
            if "DERIVATION" in fields and "REPEATS" not in fields:
                h = digest(" ".join(fields["DERIVATION"]["value"].split()))
                if h not in item["evidence"]:
                    cards[f"{log.id}/{name}/{role}"] = card
                    item["evidence"].append(h)
                    fresh = True
    if cards:
        item["cards"] = balanced(cards, 4000)
    item["stale"] = 0 if fresh else item["stale"] + 1


def shared_cards(log, specialists_only=False):
    selected = {}
    for job in log.manifest["jobs"]:
        roles = list(job["specialist_roles"])
        if not specialists_only:
            roles.extend(["postdoc_builder", "postdoc_tester", "postdoc"])
        cards = {}
        for role in roles:
            slot = job["id"] + "/" + role
            if card := log.result("card/" + slot):
                cards[slot] = card
        selected[job["team"]] = compact(cards, 6000)
        if not specialists_only:
            # Keep Kimi's actual argument even when it lacks a parseable CLAIM.
            slot = job["id"] + "/postdoc"
            row = log.call(slot)
            if row and row["status"] == "ok" and slot not in selected[job["team"]]:
                text = log.get(row["receipt"])["text"]
                if len(text.encode()) <= 6000:
                    selected[job["team"]][slot] = {"note": text, "source": digest(text)}
    return selected
