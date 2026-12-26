"""Public regressions for the finite controls, graph and evidence boundaries."""

import json
from contextlib import closing
from math import isqrt
from pathlib import Path

import pytest

from examples.erdos200.b1_scan import scan
from examples.erdos200.endpoint_experiment import run
from examples.erdos200.primitive_rough import solve
from examples.erdos200.replay_handoffs import replay
from melvyna import endpoint_scan, erdos_program, funding
from melvyna.arithmetic import difference_count, primality, primorial
from melvyna.credentials import ProblemError
from melvyna.storage import Journal, digest
from melvyna.theory import Theory

ROOT = Path(__file__).resolve().parents[1]


def test_sieve_against_trial_division():
    for bound in (0, 1, 2, 3, 1000):
        assert list(primality(bound)) == [
            n >= 2 and all(n % d for d in range(2, isqrt(n) + 1)) for n in range(bound + 1)
        ]
    assert primorial(7) == primorial(10) == 210
    assert difference_count(3, 22, 10, 6) == 0
    assert difference_count(3, 23, 10, 6) == 1


def test_full_public_sweeps():
    expected = json.loads(
        (ROOT / "examples/erdos200/primitive_rough_results.json").read_text(encoding="utf8")
    )
    prime = primality(2_000_000)
    assert [solve(k, 2_000_000, prime) for k in range(2, 15)] == expected
    assert [run(k, 999983, prime)["survivor_count"] for k in range(4, 8)] == [439, 34, 3, 0]
    assert [k for k in range(3, 17) if scan(k)[1]] == [3, 5, 6, 7, 8, 9]


def test_empty_endpoint_and_cache_isolation():
    empty = run(7, 149, primality(149))
    assert empty["H"] == empty["survivor_count"] == 0
    assert empty["negative"] == empty["positive"] == []
    endpoint_scan.rows()[0].clear()
    assert endpoint_scan.rows()[0][0] == 7
    endpoint_scan.slab(7, 0)["uncovered"].clear()
    assert set(endpoint_scan.slab(7, 0)["uncovered"]) == {"k^2", "k^8"}


@pytest.mark.parametrize(
    "status", ["formally-verified", "computationally-verified", "blind-reviewed"]
)
def test_unsubstantiated_status(tmp_path, status):
    with closing(Theory(tmp_path)) as g:
        with pytest.raises(ProblemError):
            g.add("lemma", "No proof", source="synthetic", status=status)
        assert not g.summary()["supported"]


def test_merge_order_and_bad_edges(tmp_path):
    with closing(Theory(tmp_path / "a")) as a, closing(Theory(tmp_path / "b")) as b:
        p = a.add("lemma", "parent", source="fixture")
        q = a.add("lemma", "child", source="fixture", dependencies=[p])
        a._records = dict(reversed(a._records.items()))
        for parent in ["missing", q]:
            a._records[p]["dependencies"] = [parent]
            with pytest.raises(ProblemError):
                b._merge(a)
            assert not b._records
        a._records[p]["dependencies"] = []
        b._merge(a)
        assert set(b.invalidate(p, "correction")) == {p, q}


# These are checkout drift guards, not additional historical review receipts.
SOURCE_DIGESTS = {
    "near-k-crt-bound": "d18a33df74de5ff3d126a6bac3287f3c6c3bad082b392e7b2874f63447eca52a",
    "divisor-backbone": "3fe764efc0421b178f3c04a59a677b6a228c173a9c0baacbd3b4b3300114cd60",
    "b1-endpoint-density": "4f4c3ea8d717e622e4e1109f2f6934bf9fe10c101e92bd33f0f5e88283ed6ed7",
    "endpoint-dual-barrier": "cb07d1df5170f7cd52418ff350b072c16cdb1c79637333a13903ea46607109d9",
    "low-conductor": "b7917d0e031d16c7d015f224675c4092833731d05bd84363a19cb08e3a37ecba",
}


def test_seed_sources_and_obligations(tmp_path):
    with closing(Theory(tmp_path)) as g:
        erdos_program.seed(g)
        assert len(g.summary()["supported"]) == len(SOURCE_DIGESTS) + 1
        for row in g.summary()["supported"]:
            assert row["review_origin"] == "historical attestation"
            source, receipt = row["source"].split("#")
            assert len(receipt) == 16
            text = (ROOT / source).read_text(encoding="utf8").strip()
            item = g.get(row["id"])
            if item["kind"] == "lemma":
                assert g._children[row["id"]]
            if source == "docs/erdos-200-slab.md":
                assert digest(text) == item["metadata"]["manuscript_sha256"]
            else:
                assert digest(text) == SOURCE_DIGESTS[Path(source).stem.removeprefix("erdos-200-")]
        assert any(
            r["status"] == "disputed" and r["kind"] == "equivalence" for r in g._records.values()
        )


def test_cap_has_no_epsilon():
    cfg = {
        "flags": ["--price-ceiling", "1", "1"],
        "funding": {"waves": 1, "professor": 0.3, "sol": 0, "professor_cost": 0.1, "sol_cost": 0},
        "usd": 0.3,
    }
    assert funding.plan(cfg, [{"reserved": 0.2}])
    assert funding.plan(cfg, [{"reserved": 0.2000000001}]) is None


def test_lean_target_matches_fixed_header():
    folder = ROOT / "examples/squares"
    header = (folder / "Bound.lean.in").read_text(encoding="utf8").strip().splitlines()[-1]
    assert header + " by" in (folder / "Squares.lean").read_text(encoding="utf8").splitlines()


def test_public_handoff_reconstruction(tmp_path, monkeypatch):
    """Rebuild a synthetic oversized request using only temporary journals."""
    monkeypatch.chdir(tmp_path)
    common = {"limits": {"parallel": 1, "seconds": 60}, "catalog": {}}
    obligation = {
        "id": "public",
        "definitions": "Q is a primorial",
        "acceptance": "Check the finite range",
        "source": "fixture",
    }
    parent = {
        **common,
        "swarm": {"index": 0},
        "jobs": [{"research_memory": {"obligation": obligation}}],
    }
    with closing(Journal.create(parent)) as source:
        run_id = source.id
    manifest = {
        **common,
        "council_parent": {"run": run_id},
        "blocker": {"question": "Check k=7"},
        "jobs": [{"problem": "Check k=7", "research_memory": {"team_findings": []}}],
    }
    with closing(Journal.create(manifest)) as log:
        log.checkpoint(
            "context/research/sol", {"fits": False, "request_bytes": 100001, "limit_bytes": 100000}
        )
        log.checkpoint("memory/research/postdoc", {"text": "Check every residue."})
        before = log.results()
        slot, old, new, limit = replay(log)
        assert slot == "research/sol" and 0 < new <= limit < old
        assert log.results() == before and not log.rows()
