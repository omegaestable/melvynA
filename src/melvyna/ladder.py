"""Closed-book, matched ProverBench blocks. Only the host handles source records."""

import json
import random
from collections import Counter
from statistics import mean

import httpx

from .credentials import ProblemError
from .evaluation import current_panel, prompt_digest
from .providers import ACTIVE
from .scheduler import limits, snapshot
from .solution import policy
from .storage import HOME, digest, safe_input, save
from .team import expand

REVISION = "80abe34097edf2531e3d5b07337c4cc0710bfb24"
URL = (
    "https://huggingface.co/datasets/debouter/AdvancedMathBench/resolve/"
    + REVISION
    + "/data/proverbench/test.jsonl"
)
RAW = "a71e670987a97ca8863f5fcd137e1d289ed6f7bad8456dfbcbcb03049e2a6b81"
PROJECTION = "f62d074d6bf0e48226be1e81cee827a4b2d9d6ae52a250c94afed40d191d61a9"


def project(raw):
    if digest(raw) != RAW:
        raise ProblemError("Changed ProverBench source")
    rows = [json.loads(line) for line in raw.splitlines()]
    # Never write the downloaded records, solutions, answers or source metadata.
    return [{k: row[k] for k in ("problem_id", "problem", "domain")} for row in rows]


def statements(home=HOME, *, fetch=False):
    path = home / "sources" / ("proverbench-" + REVISION + ".json")
    if not path.exists() and fetch:
        response = httpx.get(URL, timeout=30, trust_env=False, follow_redirects=True)
        response.raise_for_status()
        rows = project(response.content)
        if digest(rows) != PROJECTION:
            raise ProblemError("Unexpected ProverBench statement projection")
        save(path, safe_input(rows))
    if not path.is_file():
        raise ProblemError("Use bench ladder --fetch to prepare the pinned statements")
    rows = json.loads(path.read_bytes())
    if (
        digest(rows) != PROJECTION
        or Counter(r["domain"] for r in rows) != {"ugd": 200, "qe": 45}
        or any(len({r[k] for r in rows if r[k].strip()}) != 245 for k in ("problem_id", "problem"))
    ):
        raise ProblemError("Missing, edited or duplicate ProverBench questions")
    return rows


def pool(rows, level, split):
    if level not in ("ugd", "qe") or split not in ("screen", "holdout"):
        raise ProblemError("Unknown level or split")
    group = sorted((r for r in rows if r["domain"] == level), key=lambda r: digest(r["problem"]))
    return [r for i, r in enumerate(group) if (i % 3 == 0) == (split == "screen")]


def plan(models, rows, *, level="qe", split="screen", count=2, seed=42, effort="high", version=10):
    if type(version) is not int or version not in (9, 10, 11):
        raise ProblemError("Unknown ladder protocol")
    if type(count) is not int or not 1 <= count <= 8 or type(seed) is not int:
        raise ProblemError("Freeze one to eight matched cases and an integer seed")
    rng = random.Random(seed)
    sample = rng.sample(pool(rows, level, split), count)
    offset, order = rng.randrange(2), rng.randrange(2)
    jobs = []
    for i, row in enumerate(sample):
        seats = current_panel(ACTIVE[(i + offset) % 2])
        for mid in set(seats.values()):
            if mid not in models:
                raise ProblemError("Missing ladder worker " + mid)
            models[mid].options(effort)
        for wide in (False, True) if (i + order) % 2 == 0 else (True, False):
            label = "team" if wide else "solo" if version == 11 else "standard"
            jobs.append(
                {
                    "id": row["problem_id"] + "-" + label,
                    "arm": label,
                    "case": row["problem_id"],
                    "problem": row["problem"],
                    "sha256": digest(row["problem"]),
                    "seats": seats.copy(),
                    "expanded": wide,
                    **({"solo": True} if label == "solo" else {}),
                }
            )
    m = {
        "kind": "pilot",
        "mode": "live",
        "version": version,
        **({"review_format": 2} if version == 10 else {}),
        "suite": "proverbench",
        "source": {"revision": REVISION, "projection": PROJECTION, "sha256": RAW},
        "selection": {
            "level": level,
            "split": split,
            "count": count,
            "seed": seed,
            "effort": effort,
        },
        "effort": effort,
        "jobs": jobs,
        "catalog": snapshot(models),
        "solution": policy(),
        "roles": prompt_digest("pilot"),
        "adaptive_context": True,
        "limits": limits(26 * count, 10800 * count),
        "allow_openai": False,
        "comparison": "Matched standard and expanded solves. Same author per pair, fresh contexts. Compare human grades and resources separately.",
    }
    if version == 11:
        from .solution import focus

        focus(m)
        m["comparison"] = (
            "One solo draft versus a focused team with repairs. Same author, question and blind review. Unequal budgets."
        )
    expand(m, compact=version == 11)
    m["limits"].update(calls=(18 if version == 11 else 34) * count, input=96000)
    return safe_input(m)


def validate(wrapper, models, rows):
    m = wrapper["plan"]
    if (
        digest(m) != wrapper["digest"]
        or plan(models, rows, version=m["version"], **m["selection"]) != m
    ):
        raise ProblemError("Ladder assignment, catalog, data or prompts changed")
    return m


def comparison(jobs, scores, calls):
    """Compare only matched cases, preserving all denominators and unequal costs."""
    baseline = "solo" if any(j["arm"] == "solo" for j in jobs.values()) else "standard"
    arms = (baseline, "team")
    resources = {arm: {"attempts": 0, "known_tokens": 0, "usage_missing": 0} for arm in arms}
    for call in calls:
        job = jobs.get(call["slot"].split("/")[0])
        if not job:
            raise ProblemError("Unattributed ladder dispatch")
        stats = resources[job["arm"]]
        stats["attempts"] += 1
        usage = call.get("usage") or {}
        tokens = [
            usage.get("prompt_tokens", usage.get("input_tokens")),
            usage.get("completion_tokens", usage.get("output_tokens")),
        ]
        stats["known_tokens"] += sum(v for v in tokens if type(v) is int)
        stats["usage_missing"] += int(any(type(v) is not int for v in tokens))
    pairs = {}
    for job in jobs.values():
        pairs.setdefault(job["case"], {})[job["arm"]] = job["status"]
    blocked, missing, deltas = [], [], {}
    for case, pair in pairs.items():
        if pair.keys() != set(arms):
            raise ProblemError("Unpaired ladder assignment")
        if "blocked" in pair.values():
            blocked.append(case)
        elif any(case not in scores[arm]["cases"] for arm in arms):
            missing.append(case)
        else:
            deltas[case] = scores["team"]["cases"][case]["C"] - scores[baseline]["cases"][case]["C"]
    return {
        "scope": f"Human C means, team minus {baseline}. Blanks score zero. Blocked or ungraded pairs excluded.",
        "assigned_pairs": len(pairs),
        "scored_pairs": len(deltas),
        "blocked_pairs": blocked,
        "awaiting_pairs": missing,
        "mean_difference": mean(deltas.values()) if deltas else None,
        "team_wins": sum(d > 0 for d in deltas.values()),
        "ties": sum(d == 0 for d in deltas.values()),
        baseline + "_wins": sum(d < 0 for d in deltas.values()),
        "by_case": deltas,
        "resources": resources,
    }
