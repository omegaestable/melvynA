"""Small, source-addressable handoffs for paired campaigns."""

import re

from .providers import ROSTER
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
# The elementary reductions are inputs. See docs/erdos-200-target.md for proofs.
BRIDGE = (
    "Fix C>1 and let N<=exp(Cm), m large. In an (m+1)-term prime progression "
    "each prime p<=m/2 divides d, else two terms are multiples of p. Hence "
    "d>=exp((1/2+o(1))m)>m by PNT. Now any prime p<=m not dividing d must "
    "occur as a term, necessarily first since d>m. Index p then gives a "
    "composite. Thus all p<=m divide d and d>=exp((1+o(1))m) by PNT. "
    "Drop the first term to get m primes above m^A for every fixed A. "
    "The local product satisfies log S<=-(1+log A+o(1))m by PNT and Mertens. "
    "Choose log A>2C. U_A would give fewer than one survivor. The unresolved "
    "step is a bound on the finite region, not the local product or CRT average. "
    "A counterexample to U_A alone does not disprove the prime statement."
)
SIGNED = (
    "positive-multiplier-exclusion",
    (
        "Fix C>1, 1/2<theta<1. Q=product of primes <=k, X=(k-1)Q. For prime M<=exp(Ck), "
        "y=M^theta, B=floor((M-floor(y)-1)/X)>=1, T counts m=1,...,B for which every "
        "M-jQm (0<=j<k) is prime. If a signed sum S approximates T within 0.01, "
        "S<1/2 is equivalent to T=0. Any proposed coefficients require a derivation."
    ),
    (
        "Prove eventual T=0 uniformly, or construct an unbounded counterfamily. "
        "First attack signed cancellation on actual positive multipliers, including B=1. "
        "A density bound or an absolute mass bound alone leaves the task open."
    ),
    "docs/erdos-200-target.md",
)
BACKLOG = (
    (
        "finite-region",
        UA,
        (
            "Prove the uniform upper bound in the range N<=exp(Cm), with A chosen "
            "after C, or replace it by a weaker bound still forcing zero survivors."
        ),
        f"{RUN}/panel10/analyst#13a94376d97736cfdc7c754e01ba556dcbf71e9cf2d29269b0c3df31c18e9f0a",
    ),
    (
        "pointwise-hit",
        UA,
        (
            "Bypass counting. Prove some p in (m,m^A] hits a term for every admissible "
            "pair in this range, or prove a composite by another mechanism. Explain "
            "how the argument controls even one exceptional pair."
        ),
        "docs/erdos-200-target.md",
    ),
    (
        "prime-construction",
        (
            "Seek a fixed C and infinitely many m with an m-term progression of "
            "actual primes ending below exp(Cm)."
        ),
        (
            "Verify primality and growth together. Rough composites, a heuristic and "
            "arbitrarily long progressions with no size bound do not suffice."
        ),
        "docs/erdos-200-target.md",
    ),
)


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
    if left == float("inf"):
        cap["unbounded_time"] = True
        return True
    seconds = int(min(left, cap["seconds"]))
    reserve = sum(cap.get(k + "_seconds", 0) for k in ("review", "integration", "author", "export"))
    if seconds < reserve + 180:
        return False
    cap["seconds"] = seconds
    return True


def freeze(m, state, graph):
    index = m["swarm"]["index"]
    ledger = state.setdefault("obligations", {})
    tid = m.get("assignment")
    author = m["pool"][index % 2]

    def visits(key):
        return ledger.get(key, {}).get("visits", 0) + len(
            state.get("prior_visits", {}).get(key, [])
        )

    child = None
    focused = m.get("math_protocol") == 2
    if not focused and m.get("informed") and not tid and index % 8 in (3, 4):
        pending = graph.followups(author)
        remaining = [k for k in pending if k not in ledger]
        if remaining:
            # Alternate fresh and old tests so a stream of new gaps cannot starve the queue.
            key = remaining[-1 if index // 8 % 2 else 0]
            child = pending[key]
    if tid:
        task = state["tasks"][tid]
        t = task["task"]
        key, context, test = tid, t["question"], t["expected_evidence"]
        source = task["thread"]
    elif focused:
        from .erdos_agenda import goal

        key, context, test, source = goal(m, state)
    elif child:
        context, test, source = child["gap"], child["test"], child["source"]
    else:
        backlog = BACKLOG
        if m.get("informed"):
            from .erdos_brief import SLAB

            backlog = (SLAB, *BACKLOG)
            if state.get("evidence_protocol") == 1:
                backlog = (SIGNED, *BACKLOG, SLAB)
        options = [
            b
            for b in backlog
            if ledger.get(b[0], {}).get("stale", 0) < 2
            and not ledger.get(b[0], {}).get("candidate")
        ]
        if options and (any(b[0] not in ledger for b in options) or index % 4 == 0):
            key, context, test, source = min(options, key=lambda b: visits(b[0]))
        else:
            available = [
                r
                for r in graph.frontier("")
                if r["kind"] in ("question", "obligation")
                and ledger.get(r["id"], {}).get("stale", 0) < 2
            ]
            if not available and options:
                key, context, test, source = options[0]
            elif not available:
                return False
            else:
                node = min(available, key=lambda r: visits(r["id"]))
                key, context, test = node["id"], node["statement"], node["gap"]
                source = graph.get(key)["source"]
    shared = graph.packet(author, limit=12000)
    if child:
        shared["unverified_parent"] = {**child, "argument": graph.get(child["claim"])["derivation"]}
        m["parent_test"] = child
    if m.get("informed"):
        from .endpoint_scan import controls
        from .erdos_brief import bibliography

        shared["literature"] = state.get("bibliography") or bibliography(focused=focused)
        shared["recent_leads"] = graph.recent(author=author)
        shared["slab_controls"] = [] if state.get("evidence_protocol") == 1 else controls(index)
    previous = ledger.get(key, {}).get("by_author", {}).get(author, {})
    if focused:
        m["previous_proofs"] = list(ledger.get(key, {}).get("proof_keys", []))
    comparison = state.get("synthesis", {})
    if (
        comparison.get("unverified_native")
        and comparison.get("contributor") == author == ROSTER["deepseek"]
        and previous.get("run") == comparison["source"]
    ):
        shared["unverified_synthesis"] = comparison["unverified_native"]
    shared.update(
        instructions=SEED["instructions"],
        slice=SEED["slice"],
        target_bridge=BRIDGE,
        obligation={
            "id": key,
            "definitions": context,
            "acceptance": test,
            "source": source,
            "previous_gaps": previous.get("gaps", {}),
            "prior_cards": previous.get("cards", {}),
            "previous_attempt": previous.get("previous_attempt", {}),
        },
    )
    if tid:
        entry = next(e for e in graph.interventions() if e["receipt"] == source)
        shared.update(active_assignment=t, previous_professor=entry["brief"])
        if m.get("closure_first") and task["next_test"] != test:
            shared["retry"] = {
                "test": task["next_test"],
                "instruction": "Check this proposed test independently. Keep the original acceptance criterion.",
            }
        if m.get("expert_protocol") == 2:
            from .expert import task_checks

            if checks := task_checks(entry, t):
                shared["unverified_task_checks"] = checks
        if routing := state["tasks"][tid].get("supervisor_routing"):
            shared["supervisor_routing_unverified"] = routing
        if m.get("task_contracts"):
            shared["task_contracts"] = m["task_contracts"]
            if m.get("inherited_contracts"):
                shared["inherited_contracts"] = m["inherited_contracts"]
    if state.get("evidence_protocol"):
        from .frontier import FLOOR, packet

        shared["established"] = FLOOR
        if state.get("config", {}).get("task_routing") == 1:
            shared["mathematical_checks"] = (
                "For the endpoint slice, m=1 failure does not force every multiplier to fail. "
                "At k=7, M=4139, theta=3/4, Q=210, B=2, check 3509=121*29 at m=1 "
                "and seven primes at m=2. At k=11, theta=3/4, B=1, all 2317 prime "
                "endpoints in [25094,49519] have a hit by 79 (trial division). "
                "A larger finite witness to the same nonimplication, or "
                "changing the threshold on S when |S-T|<=.01, leaves the same gap. "
                "Identify an independent arithmetic estimate, prove it or break it. "
                "For the finite-region route with m terms, one can seek exclusion at "
                "H=floor(exp(Cm)) with (m-1)d<=H/2. Enlarge C beyond a hypothetical "
                "counterfamily's exponent before choosing A. This bypasses short start "
                "intervals for little-o only. For p>m not dividing d, m forbidden classes "
                "leave p-m allowed. Gallagher's larger sieve uses log(p)/(p-m), so "
                "the claimed bound of m starts from log(p)/m is unsupported."
            )
            if key == SIGNED[0]:
                shared["mathematical_checks"] += (
                    " For B=1 and P the product over k<p<=(1+eta)k, prescribing "
                    "M/Q=k mod p for all these primes forces P to divide M-kQ. "
                    "For fixed eta>1, P exceeds the whole window and M=kQ is composite. "
                    "For 0<eta<1, kQ+P fits but need not be prime. Test variable residues "
                    "against the actual endpoint window before drawing a conclusion."
                )
        opening = state.get("opening_evidence", {}).get("proof_packet")
        if focused:
            from .erdos_agenda import GUARDS

            shared["mathematical_checks"] = shared.get("mathematical_checks", "") + " " + GUARDS
            if m.get("expert_protocol"):
                from .erdos_agenda import ENDPOINT_TEST, GROUPING, HIGH, PIVOT

                if key in (HIGH[0], "opening-crux"):
                    shared["mathematical_checks"] += " " + GROUPING
                if tid and shared["active_assignment"]["id"] == "signed-high-conductor-packets":
                    shared["mathematical_checks"] += " " + ENDPOINT_TEST
                if key == PIVOT[0]:
                    shared["mathematical_checks"] += (
                        " For p_i=a+id and i,j in [1,k), modulo p_j we have "
                        "a p_i j(j-i)=(dj(j-i))^2. Seeking a nonresidue of this expression "
                        "on a prime progression restates exclusion. For gcd(a,d)=1 and all primes "
                        "<k dividing d, the terms are pairwise coprime since every prime dividing "
                        "i-j divides d. Jacobi reciprocity for odd terms then applies to composite "
                        "tuples too. Identify where primality enters independently."
                    )
                if advice := state.get("sol_advice", {}).get(key):
                    shared["unverified_sol_test"] = {
                        k: advice[k] for k in ("source", "gap", "test")
                    }
                    if m.get("expert_protocol") == 2:
                        shared["unverified_sol_test"].update(
                            {k: advice[k] for k in ("strongest", "overlap") if k in advice}
                        )
                if m.get("expert_protocol") == 2:
                    from .erdos_agenda import CROSS, SCREENED_GRID, SPARSE_HITS, TWO_SUMS

                    if key == CROSS[0]:
                        shared["sparse_hit_bound"] = SPARSE_HITS + " " + TWO_SUMS
                    if m.get("closure_first") and key in (HIGH[0], CROSS[0], "opening-crux"):
                        shared["latest_result"] = SCREENED_GRID
                    if key != "opening-crux":
                        prior_note = graph.attempt(key, author)
                        if not previous:
                            for note in state.get("paused_attempts", []):
                                if note["route"] == key and note["author"] == author:
                                    prior_note = {
                                        "source": f"{note['run']}/{note['slot']}#{note['receipt']}",
                                        "sha256": note["sha256"],
                                        "argument": note["argument"],
                                        "status": "unverified, interrupted council",
                                        "instruction": "Recheck the failed calculation and try its test. "
                                        "Do not treat it as a reviewed result or blocker decision.",
                                    }
                        if prior_note:
                            shared["prior_attempt"] = prior_note
        prior = shared["obligation"].pop("previous_attempt", {})
        if prior.get("argument"):
            if focused:
                from .solution import partial_fields

                fields = partial_fields(prior["argument"], flexible=bool(m.get("expert_protocol")))
                if fields:
                    shared["retry"] = {
                        "gap": fields["GAP"],
                        "test": fields["TEST"],
                        "instruction": "Try this test first if relevant. Recompute the failed step. "
                        "Reject an invalid test explicitly and use a different method. "
                        "The frozen obligation remains the acceptance criterion.",
                    }
            shared["proof_packet"] = packet(
                m["jobs"][0]["problem"],
                prior["argument"],
                context,
                test,
                source=prior["sha256"],
                objections=prior["objections"],
                omitted={"opening": digest(opening)} if opening else {},
            )
        elif tid and (derivation := entry["brief"].get("feedback", {}).get("retained")):
            shared["proof_packet"] = packet(
                m["jobs"][0]["problem"],
                derivation,
                context,
                test,
                source=digest(entry["brief"]),
                objections=[entry["brief"]["feedback"]["failed_steps"]],
                omitted={"opening": digest(opening)} if opening else {},
            )
            # Keep one copy of the complete argument in the mandatory packet.
            shared["previous_professor"] = {"summary": entry["brief"]["summary"], "source": source}
            if focused:
                shared["previous_professor"]["next_moves"] = entry["brief"]["feedback"].get(
                    "next_moves", ""
                )
        elif opening and (not focused or key == "opening-crux"):
            shared["proof_packet"] = opening
        elif opening:
            shared["opening_reference_sha256"] = digest(opening)
    elif state.get("opening_evidence"):
        shared["unverified_opening"] = state["opening_evidence"]
    if state.get("config", {}).get("proof_pair"):
        from .credentials import ProblemError

        frozen = state["bibliography"]
        if index or key != SIGNED[0] or digest(frozen) != state["config"]["proof_pair"]:
            raise ProblemError("Frozen proof pair changed or already consumed")
        shared = {"proof_packet": frozen, "obligation": shared["obligation"]}
    m["obligation"] = key
    m["corpus_sha256"] = digest(shared)
    for job, direction in zip(m["jobs"], ("prove", "disprove"), strict=True):
        if focused:
            from .erdos_agenda import focus

            job.update(
                research_memory=shared,
                isolated=False,
                focus=focus(m, key, job["team"], visits(key)),
            )
            continue
        job.update(
            research_memory=shared,
            isolated=False,
            focus=f"Try to {direction} the original assertion through obligation {key}. "
            "Resolve the acceptance test first. A failed route is not a disproof. "
            "If blocked, prove a reusable scoped lemma and name its first missing dependency.",
        )
        if m.get("informed"):
            job["focus"] = (
                (
                    "Derive the assigned implication. Isolate its weakest sufficient premise. "
                    if direction == "prove"
                    else "Try to refute the assigned implication under every stated hypothesis. "
                    "If a witness fails, derive the missing constraint and try to repair the implication. "
                )
                + f"Work on {key}. Use the acceptance test, not the team label. "
                "State how success transfers to the original problem. Give a narrower GAP "
                "and a falsifiable TEST. Avoid rederiving supplied reductions."
            )
            if state.get("evidence_protocol") == 1:
                job["focus"] += (
                    " Prioritize rigorous proof or refutation. Use numerics only to test a "
                    "specific inference. Explain what the result decides and return to the proof."
                )
    return True


def record(state, log):
    key = log.manifest.get("obligation")
    if not key:
        return
    item = state.setdefault("obligations", {}).setdefault(
        key, {"visits": 0, "stale": 0, "evidence": []}
    )
    if item.get("run") == log.id or log.id in item.get("history", {}):
        return
    if log.manifest.get("evidence_protocol") == 1 and not any(
        row["status"] == "ok"
        and row["role"] in ("author", "repair")
        and log.get(row["receipt"]).get("text", "").strip()
        for row in log.rows()
    ):
        item.setdefault("operational_failures", {})[log.id] = {
            r["slot"]: r["status"] for r in log.rows()
        }
        return
    item.update(visits=item["visits"] + 1, run=log.id)
    if log.manifest.get("joint_research"):
        author = log.manifest["pool"][log.manifest["jobs"][0]["rotation"] % 2]
        branch = item.setdefault("by_author", {}).setdefault(author, {})
        branch["run"] = log.id
        if log.manifest.get("informed"):
            branch["gaps"] = {}
    else:
        branch = item
    fresh = False
    cards = {}
    for j in log.manifest["jobs"]:
        name = j["id"]
        result = log.result("result/" + name) or {}
        if result.get("text") and log.manifest.get("solution"):
            from .workflows import excerpt

            if log.manifest.get("math_protocol") == 2:
                from .erdos_agenda import proof_key
                from .solution import partial_fields

                if fields := partial_fields(
                    result["text"], flexible=bool(log.manifest.get("expert_protocol"))
                ):
                    signature = proof_key(fields)
                    if signature not in item.setdefault("proof_keys", []):
                        item["proof_keys"].append(signature)
            prior = {"run": log.id, "sha256": digest(result["text"])}
            objections = [r["finding"] for r in result.get("review", []) if r["verdict"] != "pass"]
            if log.manifest.get("evidence_protocol") == 1:
                lemma = log.result("lemma/" + name) or {}
                objections.extend(
                    r["finding"] for r in lemma.get("review", []) if r["verdict"] != "pass"
                )
                prior.update(argument=result["text"], objections=objections)
            else:
                prior.update(
                    unverified_excerpt=excerpt(result["text"], 2600),
                    objections=[excerpt(v, 700) for v in objections],
                )
            branch["previous_attempt"] = prior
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
                branch.setdefault("gaps", {})[j["team"]] = fields["GAP"]["value"][:700]
            if {
                "CLAIM",
                "DERIVATION",
                "HYPOTHESES",
                "TEST",
            } <= fields.keys() and "REPEATS" not in fields:
                h = digest(" ".join(fields["DERIVATION"]["value"].split()))
                if h not in item["evidence"]:
                    cards[f"{log.id}/{name}/{role}"] = card
                    item["evidence"].append(h)
                    fresh = True
    if cards:
        branch["cards"] = balanced(cards, 8000)
    item["stale"] = 0 if fresh else item["stale"] + 1
    if log.manifest.get("informed"):
        obligation = log.manifest["jobs"][0]["research_memory"]["obligation"]
        item.update({k: obligation[k] for k in ("definitions", "acceptance", "source")})
        if log.manifest.get("parent_test"):
            item["parent_test"] = log.manifest["parent_test"]
        item.setdefault("history", {})[log.id] = {
            "author": author,
            "corpus": log.manifest["corpus_sha256"],
            "gaps": dict(branch.get("gaps", {})),
            "new_derivations": len(cards),
            "outcomes": {r["slot"]: r["status"] for r in log.rows()},
            "unreturned": [
                j["id"] + "/" + role
                for j in log.manifest["jobs"]
                for role in (
                    *j["specialist_roles"],
                    "postdoc",
                    *j.get("test_roles", ("postdoc_builder", "postdoc_tester")),
                )
                if not log.call(j["id"] + "/" + role)
            ],
        }


def paired_notes(log, specialists_only=False):
    """Interleave complete responses from both teams in mathematical priority order."""
    jobs = log.manifest["jobs"]
    selected = {j["team"]: {} for j in jobs}
    roles = [] if specialists_only else ["postdoc", "postdoc_builder", "postdoc_tester"]
    for role in [
        *roles,
        "postdoc_seed",
        "lemma_prover",
        "hypothesis_auditor",
        "skeptic",
        "analyst",
        "literature",
    ]:
        for job in jobs:
            if role not in roles and role not in job["specialist_roles"]:
                continue
            slot = job["id"] + "/" + role
            row = log.call(slot)
            if not row or row["status"] != "ok":
                continue
            reply = log.get(row["receipt"])
            if reply.get("actual") == row["model"] and reply["text"].strip():
                selected[job["team"]][slot] = reply["text"]
    return selected


def fit_notes(log, slot, packet, key, fits):
    """On every revision reserve the manuscript and objections before optional notes."""
    from itertools import zip_longest

    notes = packet[key]
    selected = {team: {} for team in notes}
    omitted = {}
    order = [list(values) for values in notes.values()]
    for pair in zip_longest(*order):
        for team, ref in zip(notes, pair, strict=True):
            if ref is None:
                continue
            text = notes[team][ref]
            selected[team][ref] = text
            if not fits({**packet, key: selected}):
                del selected[team][ref]
                omitted[ref] = digest(text)
    log.checkpoint(
        "notes/" + slot,
        {
            "included": [k for entries in selected.values() for k in entries],
            "omitted_sha256": omitted,
        },
    )
    return {**packet, key: selected}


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
        if log.manifest.get("lemma_review"):
            # Prioritize the two tested responses to Kimi and the actual proof.
            # Keep whole fields. A repeated failure can still be a useful countertest.
            def worth(key, cards=cards):
                labels = {f["label"] for f in cards[key]["fields"]}
                return (
                    key.endswith(
                        ("/postdoc", "/postdoc_seed", "/postdoc_tester", "/postdoc_builder")
                    ),
                    {"CLAIM", "HYPOTHESES", "DERIVATION", "TEST"} <= labels,
                    "FAILURE" in labels,
                )

            cards = {k: cards[k] for k in sorted(cards, key=worth)}
        selected[job["team"]] = compact(cards, 16000 if log.manifest.get("lemma_review") else 6000)
        if not specialists_only:
            # Keep Kimi's actual argument even when it lacks a parseable CLAIM.
            slot = job["id"] + "/postdoc"
            row = log.call(slot)
            if row and row["status"] == "ok" and slot not in selected[job["team"]]:
                text = log.get(row["receipt"])["text"]
                from .workflows import excerpt

                selected[job["team"]][slot] = {
                    "note": text if log.manifest.get("evidence_protocol") else excerpt(text, 6000),
                    "source": digest(text),
                }
    return selected
