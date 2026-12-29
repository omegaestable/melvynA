import asyncio
import json
from contextlib import closing

import httpx
import pytest

from melvyna import standalone
from melvyna.cli import dispatch, parser
from melvyna.credentials import ProblemError
from melvyna.providers import OA, OM, PROFESSOR, ROSTER, SOL, Client
from melvyna.report import export, local_usage
from melvyna.storage import Journal, digest
from melvyna.theory import Theory

PROMPT = "Check ∑ᵢ xᵢ² ≥ 0.\r\nKeep the final line.\r\n"
ANSWER = "BEST: A square is nonnegative.\nDERIVATION: By order.\nGAP: Complex case.\nTEST: i²."


def args(*extra):
    return parser().parse_args(["ask", "--text", PROMPT, *extra])


def provider(name, events, *, window=None, response="ok"):
    model = standalone.MODELS[name]
    paid = model in (SOL, PROFESSOR)
    origin = OA if paid else OM

    def handle(req):
        assert req.headers["Authorization"] == "Bearer " + ("openai" if paid else "openmathos")
        events.append((req.method, str(req.url)))
        if req.method == "GET":
            assert str(req.url) == origin + "/models"
            info = {
                "id": model,
                "input_modalities": ["text"],
                "supported_reasoning_efforts": [standalone.EFFORT[model]],
                "context_window": window if paid else (window or 1048000),
                "name": name,
                "owned_by": name,
            }
            return httpx.Response(200, json={"data": [info]})
        payload = json.loads(req.content)
        assert payload["model"] == model
        if response == "unavailable":
            return httpx.Response(524)
        if not paid:
            assert str(req.url) == OM + "/chat/completions"
            assert payload["messages"] == [{"role": "user", "content": PROMPT}]
            assert payload["reasoning_effort"] == "high"
            return httpx.Response(
                200,
                json={
                    "model": model,
                    "choices": [{"message": {"content": ANSWER}, "finish_reason": "stop"}],
                },
            )
        assert str(req.url) == OA + "/responses"
        assert payload["input"] == PROMPT and not payload["store"]
        assert payload["reasoning"] == {"effort": "max" if name == "astra" else "xhigh"}
        assert not {"previous_response_id", "tools", "instructions"}.intersection(payload)
        data = {
            "model": model if response != "wrong" else "different",
            "status": "completed",
            "output": [{"type": "message", "content": [{"type": "output_text", "text": ANSWER}]}],
            "usage": {"input_tokens": 77, "output_tokens": 100},
        }
        end = {"type": "response.completed", "response": data}
        if response == "interrupted":
            end = {"type": "response.output_text.delta", "delta": "visible fragment"}
        return httpx.Response(
            200,
            text="data: " + json.dumps(end) + "\n\n",
            headers={"content-type": "text/event-stream"},
        )

    return Client(transport=httpx.MockTransport(handle), key_loader=lambda key: key)


def run(home, events, name="astra", *, linked=False, **kwargs):
    async def go():
        flags = ["--erdos-200"] if linked else []
        m = standalone.plan(args("--live", "--model", name, *flags))
        async with provider(name, events, **kwargs) as client:
            return await standalone.send(m, client, home)

    return asyncio.run(go())


def test_offline_file_and_preview(tmp_path, monkeypatch, capsys):
    path = tmp_path / "math.md"
    path.write_bytes(PROMPT.encode())
    monkeypatch.setattr(standalone, "Client", lambda: pytest.fail("offline preview used network"))
    a = parser().parse_args(["ask", str(path)])
    assert standalone.plan(a) == standalone.plan(args())
    asyncio.run(dispatch(a))
    assert "Offline preview" in capsys.readouterr().err
    with pytest.raises(ProblemError, match="reservation"):
        standalone.plan(args("--usd", "1"))
    with pytest.raises(ProblemError, match="output tokens"):
        standalone.plan(args("--max-output-tokens", "128001"))
    for value in (" ", "x" * 144000, "sk-" + "a" * 16):
        with pytest.raises(ProblemError):
            standalone.plan(parser().parse_args(["ask", "--text", value]))
    with pytest.raises(SystemExit):
        args("--model", "kimi")


@pytest.mark.parametrize("name", ["astra", "sol", "deepseek"])
def test_single_generation_and_verified_inheritance(tmp_path, name):
    events = []
    assert run(tmp_path, events, name, linked=True) == ANSWER
    assert [event[0] for event in events] == ["GET", "POST"]
    (folder,) = (tmp_path / "runs").iterdir()
    with closing(Journal(folder.name, tmp_path, readonly=True)) as log:
        log.verify()
        assert log.remaining() == 0
        row = log.call("consult")
        assert row["model"] == standalone.MODELS[name]
        assert row["request"] == log.manifest["request_digest"]
        assert (row["reserve"] > 0) == (name != "deepseek")
        assert row["reserve"] <= 10
        assert (folder / "report/answer.md").read_bytes() == ANSWER.encode()
        export(log)
    assert local_usage(tmp_path)["attempts"] == 1
    (folder / "report/answer.md").write_text("Untrusted edit.", encoding="utf8")
    with closing(Theory(tmp_path / "campaigns" / "next")) as graph:
        graph.inherit()
        standalone.inherit(graph)
        (claim,) = [r for r in graph._records.values() if r["metadata"].get("role") == "standalone"]
        assert claim["status"] == "proposed" and claim["derivation"] == ANSWER
        assert claim["hypotheses"] == PROMPT and claim["gap"] == "Complex case."
        assert claim["id"] in graph.recent(author=ROSTER["deepseek"])
        if name == "deepseek":
            assert claim["id"] not in graph.recent(author=ROSTER["inkling"])
        assert not any(r["id"] == claim["id"] for r in graph.summary()["supported"])
    (folder / "erdos-200.json").write_text("{}", encoding="utf8")
    with closing(Theory(tmp_path / "campaigns" / "empty")) as graph:
        standalone.inherit(graph)
        assert not graph._records and graph.summary()["warnings"]


def test_no_cross_problem_memory_or_cross_provider_dependency(tmp_path):
    events = []
    run(tmp_path, events)
    run(tmp_path, events, "sol")
    assert not list(tmp_path.glob("runs/*/erdos-200.json"))
    with closing(Theory(tmp_path / "campaigns" / "next")) as graph:
        standalone.inherit(graph)
        assert not graph._records
    assert all(url.startswith(OA) for _, url in events)
    assert ROSTER["kimi"] not in standalone.MODELS.values()


@pytest.mark.parametrize("response", ["wrong", "unavailable", "interrupted"])
def test_bad_receipt_stays_unverified_and_reserved(tmp_path, response):
    events = []
    with pytest.raises(ProblemError, match="No retry"):
        run(tmp_path, events, linked=True, response=response)
    (folder,) = (tmp_path / "runs").iterdir()
    assert not (folder / "erdos-200.json").exists()
    assert not (folder / "report/answer.md").exists()
    with closing(Journal(folder.name, tmp_path)) as log:
        assert log.call("consult")["status"] == "unknown"
        assert log.call("consult")["reserve"] > 0
        assert log.manifest["jobs"][0]["sha256"] == digest(PROMPT)
    if response == "interrupted":
        assert (folder / "report/incomplete.md").read_bytes() == b"visible fragment"
    with pytest.raises(ProblemError, match=folder.name):
        run(tmp_path, events)
    assert sum(verb == "POST" for verb, _ in events) == 1


def test_small_window_never_dispatches(tmp_path):
    events = []
    with pytest.raises(ProblemError, match="window"):
        run(tmp_path, events, window=100)
    assert events == [("GET", OA + "/models")]
    assert not (tmp_path / "runs").exists()
