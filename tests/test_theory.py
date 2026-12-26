import json
from contextlib import closing

import pytest
from test_collaboration import TASKS

from melvyna import erdos_program
from melvyna.council import ERDOS_200
from melvyna.credentials import ProblemError
from melvyna.domain import parse_review
from melvyna.providers import PROFESSOR, ROSTER, SOL
from melvyna.storage import HOME, Journal, encode, save
from melvyna.theory import Theory, duplicate


def test_graph_replay_correction_and_refutation(tmp_path):
    path = tmp_path / "prior"
    with closing(Theory(path)) as g:
        a = g.add("lemma", "Original", source="record A", derivation="old proof")
        b = g.add("implication", "Then B", dependencies=[a], source="record B")
        c = g.add("obligation", "Then C", dependencies=[b], source="record C", gap="test C")
        with pytest.raises(ProblemError):
            g.invalidate(a, "circular", replacement=c)
        with pytest.raises(ProblemError):
            g.add("lemma", "Missing proof", source="record D", dependencies=["missing"])
        fixed = g.add("lemma", "Updated", source="record E", derivation="new proof")
        assert set(g.invalidate(a, "missing boundary", replacement=fixed)) == {a, b, c}
        assert g.get(a)["status"] == "corrected" and g.get(a)["derivation"] == "old proof"
        assert not g.frontier()
        assert g.get(b)["status"] == g.get(c)["status"] == "stale"
        s = g.add(
            "question",
            "Sharper lemma",
            source="request",
            gap="Try equality",
            dependencies=[fixed],
            status="open",
        )
        assert g.frontier()[0]["id"] == s
        g.invalidate(fixed, "counterexample")
        assert g.get(s)["status"] == "stale"
        assert g.get(fixed)["status"] == "refuted"
        save(path / "state.json", {"status": "finished"})
    with closing(Theory(tmp_path / "new")) as successor:
        successor.inherit()
        assert successor.get(s)["status"] == "stale"
        assert successor.get(a)["status"] == "corrected"
        assert successor.get(fixed)["status"] == "refuted"
        assert len(successor.summary()["changes"]) == 2
        assert "Sharper lemma" not in encode(successor.packet("student"))


def test_family_specific_complete_cards_and_inheritance(tmp_path):
    path = tmp_path / "prior"
    with closing(Theory(path)) as g, g.db:
        g.inherit()
        # Simulate two imported historical attestations in a committed prior graph.
        prior = g._add(
            "lemma",
            "Uniform estimate on prime endpoints",
            source="proof",
            owner="A",
            hypotheses="only if M>k",
            status="blind-reviewed",
        )
        key = g.add(
            "question",
            "Improve the bound",
            dependencies=[prior],
            source="assignment",
            owner="A",
            gap="Extend to M=k",
        )
        other = g._add(
            "lemma",
            "hidden reviewer family",
            source="unconnected",
            owner="B",
            status="blind-reviewed",
        )
        save(path / "state.json", {"status": "finished"})
    with closing(Theory(tmp_path / "successor")) as g:
        g.inherit()
        assert g.get(prior)["status"] == g.get(other)["status"] == "blind-reviewed"
        assert g.get(key)["dependencies"] == [prior]
        data = g.packet("A")
        assert key in data["theory"]["claims"]
        assert prior in data["theory"]["claims"]
        assert other not in data["theory"]["claims"]
        assert prior not in encode(g.packet("B"))
        for limit in (2, 400, 1300, 2400, 3600, 8200):
            packet = g.packet("A", limit)
            assert len(encode(packet).encode()) <= limit
            cards = packet.get("theory", {}).get("claims", {})
            assert all(set(v.get("dependencies", [])) <= cards.keys() for v in cards.values())
        assert len(g.summary()["supported"]) >= 6
        assert "Weighted signed correlation" in encode(g.frontier())


def test_semantic_repeat_redirect_preserves_evidence_and_quantifiers(tmp_path):
    original = "Show that every prime endpoint satisfies D ≤ B."
    paraphrase = "Prove each prime endpoint satisfies D <= B"
    assert duplicate(original, paraphrase)
    for different in ("D < B", "D >= B", "D ≤ b", "D ≤ B+1", "B ≤ D"):
        assert not duplicate(original, original.replace("D ≤ B", different))
    assert not duplicate(original, original.replace("every", "some"))
    with closing(Theory(tmp_path)) as g:
        one = g.add("candidate", original, source="Kimi")
        two = g.add("candidate", paraphrase, source="Sol", derivation="second argument")
        assert g.get(two)["duplicate_of"] == one
        assert g.get(two)["derivation"] == "second argument"
        assert g.summary()["supported"] == []


def test_partial_review_is_version_specific():
    body = "An exact finite reduction."
    reports = [
        parse_review(
            "VERDICT: PASS\nCRUX: The endpoint floor excludes equality in the divisor test."
            "\nFINDING: NONE\nTEST: Check the floor.",
            ERDOS_200,
            body,
            role,
            family,
        ).model_dump()
        for role, family in [("referee_a", "deepseek"), ("referee_b", "z-ai")]
    ]
    result = {"text": body, "review": reports, "standalone_pass": True, "independent_pair": True}
    assert Theory._review(result, ROSTER["inkling"]) == "blind-reviewed"
    assert Theory._review(result, ROSTER["deepseek"]) == "proposed"
    assert Theory._review({**result, "text": "Different theorem."}, ROSTER["inkling"]) == "proposed"


def test_import_task_only_and_full_response_with_long_derivation(tmp_path):
    manifest = {
        "kind": "research",
        "limits": {"calls": 3, "parallel": 1, "seconds": 100},
        "professor_waves": 2,
        "jobs": [{"id": "research", "problem": ERDOS_200, "seats": {"author": ROSTER["inkling"]}}],
    }
    long_proof = "Argument, hypotheses and boundary cases. " * 900 + "Exact final coefficient."
    feedback = {
        "retained": long_proof,
        "failed_steps": "normalization",
        "obstruction": "sign",
        "next_moves": "compare shifts",
    }
    with closing(Journal.create(manifest, tmp_path)) as log, closing(Theory(tmp_path / "g")) as g:
        for slot, role, model, body in (
            ("consult", "professor", PROFESSOR, json.dumps(TASKS)),
            ("research/sol/wave-1", "sol", SOL, "CLAIM: sharper bound\nGAP: restricted test"),
            ("consult/wave-2", "professor", PROFESSOR, json.dumps({**TASKS, "feedback": feedback})),
        ):
            log.reserve(slot, role, {"model": model, "reasoning": {"effort": "max"}})
            log.finish(slot, {"status": "ok", "actual": model, "text": body})
        g.ingest(log)
        assert g.ingest(log) == 0
        first, second = g.interventions()
        assert first["brief"] == TASKS
        assert first["responses"][0]["text"].startswith("CLAIM: sharper bound")
        assert second["brief"]["feedback"]["retained"] == long_proof
        assert first["claim"] in g.get(second["claim"])["dependencies"]


@pytest.mark.skipif(
    not (HOME / "runs" / erdos_program.HISTORY / "run.db").is_file(),
    reason="Private historical receipt unavailable in clean checkouts",
)
def test_recover_complete_historical_program(tmp_path):
    with closing(Journal(erdos_program.HISTORY)) as log, closing(Theory(tmp_path)) as g:
        g.ingest(log)
        (entry,) = g.interventions()
        assert entry["receipt"] == erdos_program.RECEIPT
        original = json.loads(log.get(entry["receipt"])["text"])
        assert entry["brief"]["feedback"]["retained"] == original["feedback"]["retained"]
        assert entry["brief"]["tasks"] == original["tasks"]
        assert len(original["tasks"]) == 3
        assert len(entry["responses"]) == 7
        sol = next(r for r in entry["responses"] if r["role"] == "sol")
        assert sol["text"] == log.get(log.call("research/sol/wave-1")["receipt"])["text"]
        assert g.get(entry["claim"])["status"] == "proposed"
        assert not g.summary()["supported"]


def test_discrete_filter_on_both_sides_of_degree_switch():
    """Finite exact-rational audit of step 1 only. No asymptotic conclusion."""
    from fractions import Fraction
    from math import ceil, isqrt, log

    def chebyshev(n, x, y):
        # y^n T_n(x/y). Powers of y cancel in the quotient.
        u, v = 1, x
        for _ in range(n):
            u, v = v, 2 * x * v - y * y * u
        return u

    for B in (1, 10):
        d = ceil(10 * log(100 * B))
        for R in (2 * d, 2 * d + 1, 4 * d + 1):
            blocks = []
            v = d
            while R > 2 * d and 2 * v <= R:
                # Exact ceiling of 4d sqrt(R/v).
                n = 1 + isqrt((16 * d * d * R - 1) // v)
                blocks.append((v, n, chebyshev(n, R + v, R - v)))
                v *= 2
            cutoff = R if R <= 2 * d else d
            for h in range(R + 1):
                W = Fraction(1)
                for a in range(1, cutoff + 1):
                    W *= Fraction(a - h, a)
                    if not W:
                        break
                if W:
                    for v, n, denominator in blocks:
                        W *= Fraction(chebyshev(n, R + v - 2 * h, R - v), denominator)
                if h == 0:
                    assert W == 1
                else:
                    # 3^(-d) < e^(-d).
                    assert abs(W) * 3**d <= 1
