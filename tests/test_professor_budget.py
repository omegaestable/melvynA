import json

import pytest
from test_core import blocker

from melvyna.cli import parser, research_manifest
from melvyna.credentials import ProblemError
from melvyna.domain import qualify
from melvyna.report import export, local_usage


def test_explicit_professor_cap(roster, tmp_path):
    question = tmp_path / "question.md"
    question.write_text("Establish the bound.")
    path = tmp_path / "blocker.json"
    path.write_text(blocker().model_dump_json())
    args = parser().parse_args(
        [
            "run",
            "research",
            "--problem",
            str(question),
            "--blocker",
            str(path),
            "--allow-openai",
            "--price-ceiling",
            "10",
            "50",
            "--professor-output",
            "128000",
            "--usd",
            "12",
            "--live",
        ]
    )
    manifest = research_manifest(args, roster)
    assert manifest["limits"]["output"] == 128000
    assert manifest["limits"]["professor_output"] == 128000
    assert qualify(blocker(), manifest, 8, 3000) == pytest.approx(6.72)
    args.usd = 5
    with pytest.raises(ProblemError, match="exceed the authorized cap"):
        research_manifest(args, roster)
    args.usd = 12
    args.professor_output = 128001
    with pytest.raises(ProblemError, match="token ceiling"):
        research_manifest(args, roster)


def test_retry_report_distinguishes_reservation_from_usage(book):
    book.checkpoint("professor-retry-reserved", {"cap_usd": 12, "reserve": 6.72})
    index = export(book)
    assert "pending or unconfirmed" in index.read_text("utf8")
    book.checkpoint(
        "professor-retry-result",
        {
            "http_status": 200,
            "receipt": {
                "status": "ok",
                "text": "Unverified claim",
                "usage": {"output_tokens": 123},
            },
        },
    )
    index = export(book)
    assert (index.parent / "professor-retry.md").read_text("utf8") == "Unverified claim"
    summary = json.loads((index.parent / "summary.json").read_bytes())
    assert summary["professor_retry"]["usage"] == {"output_tokens": 123}
    assert summary["usage"]["attempts"] == 0


def test_separate_retry_in_local_totals(tmp_path):
    from melvyna.demo import demo_manifest
    from melvyna.storage import Journal

    journal = Journal.create({**demo_manifest(), "mode": "live"}, tmp_path)
    try:
        journal.checkpoint("professor-retry-reserved", {"cap_usd": 12, "reserve": 6.72})
        journal.checkpoint(
            "professor-retry-result",
            {"receipt": {"status": "ok", "usage": {"input_tokens": 471, "output_tokens": 14939}}},
        )
        usage = local_usage(tmp_path)
        assert usage["attempts"] == 1
        assert usage["known_input"] == 471 and usage["known_output"] == 14939
    finally:
        journal.close()
