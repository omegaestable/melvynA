"""One operator-selected prompt, one model, one generation. No implicit context."""

import json
import math
import sys
from contextlib import closing
from pathlib import Path

from .context import request_bytes
from .credentials import ProblemError
from .funding import EXPERT_INPUT
from .providers import PROFESSOR, PROFESSOR_MAX, ROSTER, SOL, SOL_OUTPUT, Client
from .scheduler import Scheduler, limits, snapshot, worker_messages
from .storage import HOME, Journal, digest, safe_input, save, write

MODELS = {"astra": PROFESSOR, "sol": SOL, "deepseek": ROSTER["deepseek"]}
EFFORT = {PROFESSOR: "max", SOL: "xhigh", ROSTER["deepseek"]: "high"}
OUTPUT = {PROFESSOR: PROFESSOR_MAX, SOL: SOL_OUTPUT, ROSTER["deepseek"]: 16384}
RATES = {PROFESSOR: (16, 60), SOL: (4, 15)}


def register(sub):
    p = sub.add_parser("ask", help="Send one standalone prompt to Astra, Sol or DeepSeek")
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("file", type=Path, nargs="?", help="UTF-8 prompt file, or - for stdin")
    source.add_argument("--text", help="Literal prompt instead of a file")
    p.add_argument("--model", choices=MODELS, default="astra")
    p.add_argument("--max-output-tokens", type=int, help="Include reasoning in this limit")
    p.add_argument("--usd", type=float, default=10, help="OpenAI reservation limit (default $10)")
    p.add_argument(
        "--erdos-200",
        action="store_true",
        help="Include this question and answer as an unverified lead in future Erdos 200 campaigns",
    )
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--discover", action="store_true", help="Check the selected catalog only")
    mode.add_argument(
        "--live",
        action="store_true",
        help="Authorize one generation at the previewed limits. Default is an offline preview.",
    )


def request(prompt, model, output):
    if model in RATES:
        return {
            "model": model,
            "reasoning": {"effort": EFFORT[model]},
            "store": False,
            "stream": True,
            "max_output_tokens": output,
            "input": prompt,
        }
    return {
        "model": model,
        "messages": worker_messages("", prompt),
        "reasoning_effort": EFFORT[model],
        "stream": False,
        "max_tokens": output,
    }


def plan(a):
    from .planning import file_text

    prompt = a.text
    if prompt is None:
        prompt = (
            sys.stdin.buffer.read(EXPERT_INPUT + 1).decode("utf-8")
            if a.file == Path("-")
            else file_text(a.file)
        )
    if not safe_input(prompt).strip():
        raise ProblemError("Expected a nonempty standalone prompt")
    model = MODELS[a.model]
    output = OUTPUT[model] if a.max_output_tokens is None else a.max_output_tokens
    if not 1 <= output <= OUTPUT[model]:
        raise ProblemError(f"Choose 1 to {OUTPUT[model]} output tokens for {a.model}")
    payload = request(prompt, model, output)
    size = request_bytes(payload) + 128
    if size > EXPERT_INPUT:
        raise ProblemError(f"Standalone input needs {size} bytes, limit {EXPERT_INPUT}")
    x, y = RATES.get(model, (0, 0))
    reserve = (size * x + output * y) / 1_000_000
    if not math.isfinite(a.usd) or a.usd < reserve:
        raise ProblemError(f"One {a.model} request requires a USD {reserve:.6f} reservation")
    cap = limits(1, output=output, reserve=0)
    cap.update(input=size, parallel=1, usd=reserve, unbounded_time=True)
    return {
        "kind": "standalone",
        "version": 1,
        "mode": "live" if a.live else "preview",
        "model": model,
        "effort": EFFORT[model],
        "allow_openai": a.live and model in RATES,
        "price_ceiling": {"input": x, "output": y} if model in RATES else None,
        "erdos_200": a.erdos_200,
        "catalog": {},
        "limits": cap,
        "request_digest": digest(payload),
        "jobs": [{"id": "answer", "problem": prompt, "sha256": digest(prompt)}],
    }


async def discover(m, client):
    model = m["model"]
    if model in RATES:
        m["paid_windows"] = await client.discover_paid([model])
        window = m["paid_windows"][model]
    else:
        models = await client.discover()
        if model not in models or models[model].id != model:
            raise ProblemError("DeepSeek unavailable")
        models[model].options(EFFORT[model])
        m["catalog"] = snapshot({model: models[model]})
        window = models[model].context_window
    if window is not None and window < m["limits"]["input"] + m["limits"]["output"]:
        raise ProblemError("Selected model window is too small for this standalone request")
    return window


def verified_answer(log):
    """Recheck the source journal, never trust an edited Markdown export."""
    log.verify()
    m = log.manifest
    if m["kind"] != "standalone" or m["mode"] != "live" or m["version"] != 1:
        raise ProblemError("Expected a standalone journal")
    job, model = m["jobs"][0], m["model"]
    row = log.call("consult")
    if not row or row["status"] != "ok" or len(log.rows()) != 1:
        return None
    reply = log.get(row["receipt"])
    if not (
        model in EFFORT
        and model == row["model"] == reply["actual"]
        and job["sha256"] == digest(job["problem"])
        and m["request_digest"] == row["request"]
        and log.get(row["request"]) == request(job["problem"], model, m["limits"]["output"])
        and reply["text"].strip()
    ):
        raise ProblemError("Standalone answer does not match the frozen prompt and model")
    return reply["text"]


def export(log, root, summary, lines):
    answer = verified_answer(log)
    row = log.call("consult") or {}
    m = log.manifest
    status = row.get("status", "undispatched")
    summary.update(status=status, reserved_usd=row.get("reserve", 0), erdos_200=m["erdos_200"])
    lines.extend([f"## {m['model']} · {status}", "", m["jobs"][0]["problem"], ""])
    if answer:
        write(root / "answer.md", answer)
        lines.extend(["[Full answer, unverified](answer.md)", ""])
        if m["erdos_200"]:
            save(log.path / "erdos-200.json", {"manifest": digest(m), "receipt": row["receipt"]})
    elif row.get("receipt"):
        receipt = log.get(row["receipt"])
        lines.append(receipt["error"] or status)
        if receipt.get("text"):
            write(root / "incomplete.md", receipt["text"])
            lines.append("[Incomplete response, excluded from theory](incomplete.md)")
    save(root / "summary.json", summary)
    save(root / "evidence.json", log.results())
    write(root / "index.md", "\n".join(lines) + "\n")
    return root / "index.md"


async def send(m, client, home=HOME):
    from .report import export as report

    model = m["model"]
    if m["mode"] != "live" or model not in EFFORT or (model in RATES and not m["allow_openai"]):
        raise ProblemError("A standalone generation requires --live")
    await discover(m, client)
    cap = m["limits"]
    payload = request(m["jobs"][0]["problem"], model, cap["output"])
    x, y = RATES.get(model, (0, 0))
    cost = ((request_bytes(payload) + 128) * x + cap["output"] * y) / 1_000_000
    if digest(payload) != m["request_digest"] or cost != cap["usd"]:
        raise ProblemError("Standalone request changed after planning")
    role = {PROFESSOR: "professor", SOL: "sol"}.get(model, "specialist")
    with closing(Journal.create(m, home)) as log:
        print("Run", log.id, log.path / "report", file=sys.stderr, flush=True)
        try:
            reply = await Scheduler(log, client)._dispatch("consult", role, payload, cost)
        finally:
            report(log)
        if reply.status != "ok":
            raise ProblemError(f"Standalone request {reply.status} ({reply.error}). No retry.")
        return reply.text


async def launch(a):
    m = plan(a)
    cap = m["limits"]
    price = f"USD {cap['usd']:.6f} maximum reservation" if cap["usd"] else "project quota"
    print(
        f"{m['model']} {m['effort']} | one prompt | {cap['output']} output tokens max | {price}",
        file=sys.stderr,
    )
    if not (a.live or a.discover):
        print("Offline preview. Use --live to send once.", file=sys.stderr)
        return
    async with Client(wait_for_completion=True) as client:
        if a.discover:
            print("Available. Context window", await discover(m, client) or "unknown")
            return
        answer = await send(m, client)
        if not sys.stdout.isatty() and hasattr(sys.stdout, "buffer"):
            sys.stdout.buffer.write(answer.encode("utf-8"))
        else:
            print(answer)


def inherit(graph):
    """Only expressly linked, completed answers can become proposals in a new graph."""
    import sqlite3

    from .solution import partial_fields
    from .workflows import manuscript

    home = graph.path.parent.parent
    for marker in sorted((home / "runs").glob("*/erdos-200.json"), key=lambda p: p.stat().st_mtime):
        try:
            with closing(Journal(marker.parent.name, home, readonly=True)) as log:
                answer = verified_answer(log)
                m = log.manifest
                row = log.call("consult")
                if (
                    not answer
                    or m["erdos_200"] is not True
                    or json.loads(marker.read_bytes())
                    != {
                        "manifest": digest(m),
                        "receipt": row["receipt"],
                    }
                ):
                    raise ProblemError("Standalone linkage mismatch")
                fields = partial_fields(manuscript(answer)[1])
                graph.add(
                    "candidate",
                    fields.get("BEST") or answer.strip().split("\n\n", 1)[0],
                    hypotheses=m["jobs"][0]["problem"],
                    derivation=answer,
                    # A future blind referee cannot also supply the author's argument.
                    owner=m["model"] if m["model"] == ROSTER["deepseek"] else "",
                    gap=fields.get("GAP") or "Independently check this standalone argument.",
                    experiment=fields.get("TEST", ""),
                    model=m["model"],
                    role="standalone",
                    source=f"{log.id}/consult#{row['receipt']}",
                )
        except (ProblemError, OSError, ValueError, KeyError, TypeError, sqlite3.Error) as exc:
            with graph.db:
                graph._warn(f"Skipped standalone {marker.parent.name}: {type(exc).__name__}")
