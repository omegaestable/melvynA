"""Small trusted checks. Arbitrary artifacts can only run in explicitly pinned containers."""

import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

import httpx

from . import USER_AGENT
from .credentials import ProblemError, redact
from .storage import digest, safe_input

AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
MAX_OUTPUT = 65536


def arxiv_search(query, count=5, *, newest=False):
    """Metadata only. A retrieved title cannot discharge a proof obligation."""
    if not 1 <= count <= 20 or not 1 <= len(query) <= 300:
        raise ProblemError("Invalid literature query")
    result = httpx.get(
        "https://export.arxiv.org/api/query",
        params={
            "search_query": safe_input(query),
            "max_results": count,
            "start": 0,
            **({"sortBy": "submittedDate", "sortOrder": "descending"} if newest else {}),
        },
        headers={"User-Agent": USER_AGENT + " (mathematical bibliography)"},
        timeout=30,
        trust_env=False,
        follow_redirects=False,
    )
    result.raise_for_status()
    if len(result.content) > 2_000_000 or b"<!DOCTYPE" in result.content.upper():
        raise ProblemError("Unsafe metadata response")
    ns = "{http://www.w3.org/2005/Atom}"
    try:
        rows = ET.fromstring(result.content).findall(ns + "entry")
    except ET.ParseError:
        raise ProblemError("Invalid bibliographic response") from None
    if any("/api/errors" in (r.findtext(ns + "id") or "") for r in rows):
        raise ProblemError("arXiv rejected the query")
    return [
        {
            "url": r.findtext(ns + "id"),
            "title": r.findtext(ns + "title"),
            "authors": [a.findtext(ns + "name") for a in r.findall(ns + "author")],
            "abstract": r.findtext(ns + "summary"),
            "updated": r.findtext(ns + "updated"),
            "status": "unverified_lead",
        }
        for r in rows[:count]
    ]


def literature_search(query, *, newest=False):
    """Only public operator-provided query text may cross the search boundary."""
    try:
        leads = safe_input(arxiv_search(query, count=3, **({"newest": True} if newest else {})))
    except httpx.HTTPStatusError as exc:
        return {"status": "unavailable", "error": f"http_{exc.response.status_code}", "leads": []}
    except (ProblemError, httpx.HTTPError, ValueError):
        return {"status": "unavailable", "error": "search_failed", "leads": []}
    return {"status": "unverified_leads" if leads else "empty", "leads": leads}


def check_source(source, claim, available):
    """Validate a structured exact citation against a supplied transcription."""
    item = source.get("statements", {}).get(claim.get("locator"))
    if not item or not source.get("version") or source["version"] != claim.get("version"):
        return False
    return (
        item.get("statement") == claim.get("statement")
        and bool(item.get("statement"))
        and isinstance(item.get("hypotheses"), list)
        and all(isinstance(h, str) and h.strip() for h in item["hypotheses"])
        and set(item["hypotheses"]).issubset(available)
    )


def scoped_rename(text, start, end, old, new):
    """Check a single reader-selected binder scope. No unrestricted global rewrites."""
    if not (0 <= start < end <= len(text) and old.isidentifier() and new.isidentifier()):
        raise ProblemError("Invalid scope or identifier")
    section = text[start:end]

    def symbol(s):
        return re.compile(r"(?<![\w\\])" + re.escape(s) + r"(?!\w)")

    if symbol(new).search(section) or not symbol(old).search(section):
        raise ProblemError("Name collision or missing binder")
    updated = symbol(old).sub(new, section)
    if symbol(new).sub(old, updated) != section:
        raise ProblemError("Non-reversible rewrite")
    return text[:start] + updated + text[end:]


def same_binders(left, right):
    return re.findall(r"∀|∃|\\forall\b|\\exists\b", left) == re.findall(
        r"∀|∃|\\forall\b|\\exists\b", right
    )


def squares_examples():
    rows = []
    for x in range(-8, 9):
        for y in range(-8, 9):
            gap = 2 * (x * x + y * y) - (x + y) ** 2
            if gap != (x - y) ** 2 or gap < 0 or (gap == 0) != (x == y):
                raise ProblemError("Exact-arithmetic regression")
            rows.append([x, y, gap])
    return {
        "scope": "integer grid [-8,8]^2 only",
        "support": "computed",
        "checked": len(rows),
        "equal": sum(g == 0 for x, y, g in rows),
        "digest": digest(rows),
        "rows": rows,
    }


def lean_source(header, body):
    """Construct the declaration from a trusted header rather than accept a replacement."""
    match = re.fullmatch(
        r"(?:(?:import [\w.]+|open [\w. ]+)\r?\n)*theorem ([A-Za-z]\w*) [^\n]+ :=\s*", header
    )
    if not match or not re.match(r"^by\b", body.strip()):
        raise ProblemError("Expected fixed theorem header and proof body")
    if re.search(
        r"\b(sorry|admit|axiom|native_decide|unsafe|opaque|theorem|lemma|run_tac|set_option|import|def|syntax|macro|elab|instance)\b|#|--|/-",
        body,
    ):
        raise ProblemError("Unapproved declaration, placeholder or command")
    name = match[1]
    # Keep all proof lines inside a single indented block.
    source = (
        header.rstrip()
        + "\n  "
        + "\n  ".join(body.strip().splitlines())
        + "\n#print axioms "
        + name
        + "\n"
    )
    return name, source


def audit_axioms(name, output):
    if "sorry" in output or "error:" in output:
        return False
    matches = re.findall(
        re.escape("'" + name + "'")
        + r" (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)",
        output,
    )
    return len(matches) == 1 and {x.strip() for x in matches[0].split(",") if x.strip()} <= AXIOMS


def isolated(kind, source, *, timeout=45):
    """Run with no repository mount, network, writable root or inherited provider env."""
    config = {
        "python": ("main.py", ["python", "-I", "-B", "/input/main.py"]),
        "lean": ("Main.lean", ["lean", "-j1", "-T", "500000", "/input/Main.lean"]),
        "tex": (
            "main.tex",
            [
                "pdflatex",
                "-no-shell-escape",
                "-halt-on-error",
                "-interaction=nonstopmode",
                "-output-directory=/tmp",
                "/input/main.tex",
            ],
        ),
    }
    filename, command = config[kind]
    image = os.environ.get("MELVYNA_" + kind.upper() + "_IMAGE", "")
    docker = shutil.which("docker")
    info = {"kind": kind, "sha256": digest(source), "command": command, "status": "unavailable"}
    if not docker or not re.fullmatch(r"[a-z0-9./_-]+@sha256:[a-f0-9]{64}", image):
        return {**info, "reason": "Docker or pinned local image missing"}
    info["image"] = image
    safe_input(source)
    cid = "melvyna-" + uuid.uuid4().hex
    env = {
        k: v
        for k, v in os.environ.items()
        if k.upper()
        in {
            "PATH",
            "SYSTEMROOT",
            "HOME",
            "USERPROFILE",
            "TEMP",
            "TMP",
            "WINDIR",
            "LOCALAPPDATA",
            "APPDATA",
        }
    }
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / filename).write_bytes(source.encode())
        args = [
            docker,
            "run",
            "--name",
            cid,
            "--rm",
            "--pull=never",
            "--network=none",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--pids-limit=32",
            "--cpus=1",
            "--memory=2g",
            "--memory-swap=2g",
            "--user=65534:65534",
            "--tmpfs=/tmp:size=64m,noexec,nosuid",
            "--mount",
            f"type=bind,src={root},dst=/input,readonly",
            "--entrypoint",
            command[0],
            image,
            *command[1:],
        ]
        proc = subprocess.Popen(
            args,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            env=env,
            cwd=root,
        )
        output = bytearray()

        def read():
            while chunk := proc.stdout.read(4096):
                output.extend(chunk)
                if len(output) > MAX_OUTPUT:
                    proc.kill()
                    break

        worker = threading.Thread(target=read, daemon=True)
        worker.start()
        try:
            proc.wait(timeout=timeout)
            status = (
                "ok"
                if proc.returncode == 0
                else "unavailable"
                if proc.returncode in (125, 126, 127)
                else "failed"
            )
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            status = "timeout"
        finally:
            worker.join(timeout=2)
            if proc.returncode != 0:
                subprocess.run(
                    [docker, "rm", "-f", cid],
                    capture_output=True,
                    env=env,
                    cwd=root,
                    timeout=10,
                    check=False,
                )
        if len(output) > MAX_OUTPUT:
            status = "output_limit"
        return {
            **info,
            "status": status,
            "exit": proc.returncode,
            "output": redact(output[:MAX_OUTPUT].decode("utf8", "replace")),
        }


def check_text(task, job, data):
    if task == "notation":
        original = updated = job["problem"]
        steps = data["renames"]
        if not isinstance(steps, list) or not 1 <= len(steps) <= 100:
            return {"status": "no_bounded_rewrite"}
        for step in steps:
            scope = step["scope"]
            start = updated.find(scope)
            if (
                not scope
                or start < 0
                or updated.find(scope, start + 1) != -1
                or not step["type"].strip()
            ):
                return {"status": "ambiguous_scope"}
            updated = scoped_rename(updated, start, start + len(scope), step["old"], step["new"])
        matches = updated == data["rewritten"] and same_binders(original, updated)
        return {
            "status": "reversible" if matches else "mismatch",
            "original": digest(original),
            "replayed": digest(updated),
            "scope": "lexical check only, review binding and meaning",
        }
    sources = {r["id"]: r for r in job["sources"]}
    cards = data["citations"]
    if not isinstance(cards, list) or not 1 <= len(cards) <= 100:
        return {"status": "no_checked_citations"}
    results = []
    for card in cards:
        source = sources.get(card["id"])
        matched = False
        if source:
            try:
                matched = check_source(
                    json.loads(source["content"]), card, job.get("hypotheses", [])
                )
            except (ValueError, TypeError, AttributeError):
                pass
        results.append(
            {
                "id": card["id"],
                "sha256": source["sha256"] if source else None,
                "matched": matched,
                "locator": card.get("locator"),
            }
        )
    return {
        "status": "matched" if all(c["matched"] for c in results) else "unverified",
        "citations": results,
        "scope": "transcription and supplied hypotheses only",
    }


def check_candidate(task, job, output):
    if task in ("notation", "literature"):
        try:
            return check_text(task, job, json.loads(output))
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError, ProblemError):
            return {"status": "rejected", "reason": "Invalid structured proposal or unsafe rewrite"}
    if task == "compute":
        blocks = re.findall(r"\x60{3}python\n(.*?)\x60{3}", output, re.DOTALL)
        if len(blocks) != 1:
            return {"status": "no_single_program"}
        return {**isolated("python", blocks[0]), "scope": "experiment only", "program": blocks[0]}
    if task == "formalize" and job.get("header"):
        try:
            name, program = lean_source(job["header"], output)
        except ProblemError as e:
            return {"status": "rejected", "reason": str(e)}
        check = isolated("lean", program)
        check["axioms_ok"] = check["status"] == "ok" and audit_axioms(name, check["output"])
        check["source"] = program
        check["scope"] = "compiler diagnostic only, independent target comparison required"
        return check
    return {"status": "not_checked"}
