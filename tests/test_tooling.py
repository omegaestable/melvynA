import json
import runpy
from pathlib import Path

import httpx
import pytest

from melvyna.credentials import ProblemError
from melvyna.storage import digest
from melvyna.tooling import (
    arxiv_search,
    audit_axioms,
    check_candidate,
    check_source,
    isolated,
    lean_source,
    same_binders,
    scoped_rename,
    squares_examples,
)


def test_citation_entailment():
    source = {
        "version": "v2",
        "statements": {
            "Theorem 2": {
                "statement": "converges uniformly",
                "hypotheses": ["compact", "equicontinuous"],
            }
        },
    }
    card = {"version": "v2", "locator": "Theorem 2", "statement": "converges uniformly"}
    hypotheses = ["compact", "equicontinuous"]
    assert check_source(source, card, hypotheses)
    assert not check_source(source, card, ["compact"])
    for change in [
        {"version": "v1"},
        {"locator": "Theorem 99"},
        {"statement": "converges everywhere"},
    ]:
        assert not check_source(source, {**card, **change}, hypotheses)


def test_quantifiers_and_collisions():
    s = "∀ x ∃ y, x < y. Elsewhere x."
    end = s.index(".")
    assert scoped_rename(s, 0, end, "x", "t") == "∀ t ∃ y, t < y. Elsewhere x."
    with pytest.raises(ProblemError):
        scoped_rename(s, 0, end, "x", "y")
    assert not same_binders(s, "∃ y ∀ x, x < y")
    assert not same_binders(r"\forall x\exists y", r"\exists y\forall x")


def test_exact_controls():
    examples = squares_examples()
    assert examples["checked"] == 289 and examples["equal"] == 17
    assert examples["support"] == "computed"
    x, y = 10**16, 10**16 + 1
    assert float(x) == float(y) and 2 * (x * x + y * y) - (x + y) ** 2 == 1


def test_finite_quotient_tables():
    run = runpy.run_path("examples/quotient/check.py")["run"]
    assert run() == {"quotients": 15, "ordered_triples": 4721, "zero_sum_triples": 586}
    x, y, z = 1, 1, 3
    total = x**3 + y**3 + z**3
    assert (x + y + z) % 5 == (total - 3 * x * y * z) % 5 == 0 and (total - x * y * z) % 5 == 1


def test_lean_gate():
    fixed = "theorem checkMe (x : Nat) : x = x :="
    name, source = lean_source(fixed, "by\n  rfl")
    assert source.startswith(fixed) and name == "checkMe"
    for body in (
        "by sorry",
        "by admit",
        "theorem other : True := by trivial",
        "by\n  native_decide",
        "by rfl\naxiom hidden : False",
        "by rfl\n#print axioms x",
    ):
        with pytest.raises(ProblemError):
            lean_source(fixed, body)
    assert audit_axioms(
        name, "'checkMe' depends on axioms: [propext, Classical.choice, Quot.sound]"
    )
    assert audit_axioms(name, "'checkMe' does not depend on any axioms")
    for bad in (
        "'checkMe' depends on axioms: [sorryAx]",
        "'checkMe' depends on axioms: [strange]",
        "'other' does not depend on any axioms",
        "",
    ):
        assert not audit_axioms(name, bad)


def test_no_unsafe_host_fallback(monkeypatch):
    monkeypatch.setattr("melvyna.tooling.shutil.which", lambda _: None)
    for kind in ("python", "tex", "lean"):
        assert isolated(kind, "host code")["status"] == "unavailable"


def test_arxiv_leads(monkeypatch):
    def get(url, **kwargs):
        assert url == "https://export.arxiv.org/api/query" and not kwargs["follow_redirects"]
        return httpx.Response(
            200,
            request=httpx.Request("GET", url),
            content=b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Example</title></entry></feed>',
        )

    monkeypatch.setattr(httpx, "get", get)
    assert arxiv_search("test")[0]["status"] == "unverified_lead"


def test_lexical_replay():
    text = "∀ x ∃ y, x < y. Elsewhere x."
    job = {"problem": text}
    data = {
        "renames": [{"scope": "∀ x ∃ y, x < y", "old": "x", "new": "t", "type": "real"}],
        "rewritten": "∀ t ∃ y, t < y. Elsewhere x.",
    }

    def check():
        return check_candidate("notation", job, json.dumps(data))["status"]

    assert check() == "reversible"
    data["rewritten"] = "∃ t ∀ y, t < y. Elsewhere x."
    assert check() == "mismatch"
    data["renames"][0]["scope"] = "x"
    assert check() == "ambiguous_scope"
    data["renames"][0]["scope"] = "∀ x ∃ y, x < y"
    data["renames"][0]["new"] = "y"
    assert check() == "rejected"


def test_source_hypothesis_is_not_model_supplied():
    text = Path("examples/squares/source.json").read_text(encoding="utf8")
    job = {"sources": [{"id": "source-1", "content": text, "sha256": digest(text)}]}
    data = {
        "citations": [
            {
                "id": "source-1",
                "version": "local-v1",
                "locator": "Identity 1",
                "statement": json.loads(text)["statements"]["Identity 1"]["statement"],
                "hypotheses": ["x and y are real"],
            }
        ]
    }

    def check():
        return check_candidate("literature", job, json.dumps(data))["status"]

    assert check() == "unverified"
    job["hypotheses"] = ["x and y are real"]
    assert check() == "matched"
    data["citations"][0]["id"] = "hallucination"
    assert check() == "unverified"
    assert check_candidate("literature", job, "no json")["status"] == "rejected"
