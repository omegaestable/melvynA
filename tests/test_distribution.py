from pathlib import Path

from melvyna.demo import ROOT, demo_manifest


def test_bundled_controls_match_examples(monkeypatch, tmp_path):
    for name in ("problem.md", "correct.md", "flawed.md"):
        assert (ROOT / name).read_text("utf8") == (Path("examples/squares") / name).read_text(
            "utf8"
        )
    monkeypatch.chdir(tmp_path)
    assert [job["id"] for job in demo_manifest()["jobs"]] == ["correct", "flawed"]
