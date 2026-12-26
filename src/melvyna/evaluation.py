"""Allowlisted statement acquisition, independent of the inference broker."""

import json
import random
import statistics
from pathlib import Path

import httpx

from .calibration import bindings
from .collaboration import INTEGRATE, MEMORY, RECOVERY, SOL_BRIEF
from .credentials import ProblemError
from .providers import ACTIVE, LEGACY_MUSE, REFEREE, ROSTER
from .roles import (
    CARDS,
    DIAGNOSIS,
    FOLLOW_UP,
    FOLLOW_UP_BRIEF,
    FORMATS,
    POLICY,
    PROFESSOR_BRIEF,
    PROFESSOR_MODE,
    QUICK,
    SEARCH_PLAN,
    SYNTHESIS,
    WORKSHOP,
    WORKSHOP_DRAFT,
)
from .scheduler import limits, snapshot
from .storage import HOME, digest, safe_input, save

BASE = "https://1stproof.org/assets/docs/"
REV = "5908aab1a1067d0e858294950537d0c471d7bb7f"
REPO = f"https://raw.githubusercontent.com/1stproof/batch-3/{REV}/batch-3-raw-outputs/inputs/"
SOURCES = {
    "week2": (
        BASE + "batch2-community-week2.tex",
        "973ed99319a46bb7879d9eadebfa7d5c99de6ed2182aee894f7058491f45e9ba",
    ),
    "prompt": (
        BASE + "openai-system-c-prompt.txt",
        "c413599b61a82f0ff12263efdc56b1251ab3dd4aa3dc0f7f4807c0bcc34ea910",
    ),
    "batch3": (
        REPO + "problem-statements.json",
        "32c7a210bed80c03800c49b96074c70e000985cc6cf9f20f9f5729ab477e33b2",
    ),
    "patch": (
        REPO + "problem-statements-doran-corrected.json",
        "7ab9346a81f0edfa600e1e5969ec411a1d770f6d7f7167908cc2dc9ecc6257fc",
    ),
}


def source_files(home=HOME, download=False):
    folder = home / "sources"
    folder.mkdir(parents=True, exist_ok=True)
    data = {}
    for key, (url, expected) in SOURCES.items():
        path = folder / key
        if download and not path.is_file():
            response = httpx.get(url, timeout=30, trust_env=False, follow_redirects=False)
            response.raise_for_status()
            if digest(response.content) != expected:
                raise ProblemError(f"Changed {key} source")
            path.write_bytes(response.content)
        if not path.is_file() or digest(path.read_bytes()) != expected:
            raise ProblemError(f"Missing or changed {key}. Run bench fetch and verify the source.")
        data[key] = path.read_bytes().decode("utf-8")
    return data


def extract(data):
    def entries(key):
        rows = json.loads(data[key])["problems"]
        result = {r["id"]: r["latex"] for r in rows}
        if len(result) != len(rows):
            raise ProblemError("Duplicate statement")
        return result

    original, patch = entries("batch3"), entries("patch")
    if set(original) != {f"prob-{i:03d}" for i in range(1, 11)} or set(patch) != {"prob-010"}:
        raise ProblemError("Unexpected correction set")
    original.update(patch)
    cases = {"B3-" + k: v for k, v in original.items()}
    week = data["week2"]
    if week.count(r"\section{Problem C4}") != 1:
        raise ProblemError("Invalid community source boundary")
    body = week.split(r"\section{Problem C4}")[1].split(r"\end{document}")[0].strip()
    macros = "\n".join(
        l
        for l in week.splitlines()
        if l.startswith((r"\newcommand{\PP}", r"\DeclareMathOperator{\slim}"))
    )
    cases["C4"] = macros + "\n" + body
    cases["B3-prob-005"] = (
        cases["B3-prob-005"]
        .removeprefix(r"\begin{Ques}\label[Ques]{ques:main}")
        .removesuffix("end{Ques}")
        .strip()
    )
    baseline = data["prompt"].strip().split("\n", 1)[1].strip()
    if baseline.count("[Question]") != 1:
        raise ProblemError("Unexpected baseline format")
    return cases, baseline


def rotations(models, seed):
    ids = list(models)
    if not ids or len(set(ids)) != len(ids):
        raise ProblemError("Invalid rotation roster")
    random.Random(seed).shuffle(ids)
    return [ids[j:] + ids[:j] for j in range(len(ids))]


def prompt_digest(kind=None, quick=False, *, version=None):
    if kind == "firstproof-workshop":
        cards = [POLICY, CARDS, WORKSHOP, SYNTHESIS]
        if version != 7:
            cards.extend([WORKSHOP_DRAFT, QUICK])
        return digest(cards)
    if quick:
        return digest([POLICY, CARDS, QUICK])
    if kind == "research":
        return digest(
            [
                POLICY,
                CARDS,
                DIAGNOSIS,
                MEMORY,
                INTEGRATE,
                RECOVERY,
                SOL_BRIEF,
                FORMATS["literature"],
                SEARCH_PLAN,
                SYNTHESIS,
                PROFESSOR_BRIEF,
                PROFESSOR_MODE,
                FOLLOW_UP,
                FOLLOW_UP_BRIEF,
                WORKSHOP,
            ]
        )
    return digest([POLICY, CARDS, FORMATS[kind]] if kind in FORMATS else [POLICY, CARDS])


def panel(team, author, use_muse):
    alternate = "inkling" if author == "kimi" else "kimi"
    # Three families require two fresh samples of the author for independent routes.
    return {
        "author": team[author],
        "strategy": team["kimi" if use_muse else author],
        "skeptic": team["inkling" if use_muse else author],
        "referee_a": team["glm"],
        "referee_b": team["muse" if use_muse else alternate],
    }


def restrict_to_quotients(statement):
    """A curator-specified subproblem. No result here settles the general question."""
    intro = r"Let $\mathbb{H}$ be a hyperfield with multivalued addition operator $\boxplus$. "
    if not statement.startswith(intro):
        raise ProblemError("Unexpected hyperfield statement")
    restriction = r"""Work only in the following restricted class. Let $K$ be any commutative field,
$G$ a subgroup of $K^\times$, and $\mathbb{H}=K/G$ the quotient hyperfield. Write
$[u]=uG$, with $[0]=\{0\}$, $[u][v]=[uv]$ and
$[u]\boxplus[v]=\{[a+b]: a\in[u],\ b\in[v]\}$. Extend addition to subsets by union.
Resolve the following question for these quotient hyperfields only. Include the zero
cases and all characteristics. No claim about other hyperfields is requested.

"""
    return restriction + statement.removeprefix(intro)


def historical_panel(team, author):
    seats = dict.fromkeys(("author", "strategy", "skeptic"), team[author])
    seats["referee_a"] = team["glm" if author == "inkling" else "inkling"]
    if reviewer := team.get("deepseek", team.get("muse")):
        seats["referee_b"] = reviewer
    return seats


def current_panel(author, *, reviewer=ROSTER[REFEREE]):
    if author not in ACTIVE:
        raise ProblemError("Author outside the project rotation")
    other = "deepseek" if author == "inkling" else "inkling"
    seats = {
        "author": ROSTER[author],
        "strategy": ROSTER[author],
        "skeptic": ROSTER[author],
        "referee_a": ROSTER[other],
    }
    if reviewer:
        seats["referee_b"] = reviewer
    return seats


def make_plan(
    models,
    data,
    seed=20261221,
    use_muse=True,
    *,
    effort=None,
    compact=False,
    suite="firstproof-pilot",
    councils=None,
    quick=False,
    parallel=2,
    version=6,
):
    if type(parallel) is not int or not 1 <= parallel <= 8:
        raise ProblemError("Parallelism must be between 1 and 8")
    if quick and (suite != "firstproof-quotient" or not councils):
        raise ProblemError("Quick benchmark runs require a restricted council")
    cases, baseline = extract(data)
    if suite == "firstproof-workshop":
        if version not in (6, 7, 8) or councils is not None or compact:
            raise ProblemError("Workshop uses two matched panels per full question")
        version = 7 if version == 7 else 8
        for mid in ROSTER.values():
            if mid not in models:
                raise ProblemError("Missing workshop worker")
            models[mid].options(effort)
        jobs = []
        order = [("F", "deepseek"), ("R", "inkling")]
        random.Random(seed).shuffle(order)
        for case in ("B3-prob-005", "B3-prob-008"):
            for arm, author in order:
                jobs.append(
                    {
                        "id": case + "_" + arm,
                        "case": case,
                        "arm": arm,
                        "problem": cases[case],
                        "sha256": digest(cases[case]),
                        "seats": current_panel(author),
                    }
                )
            order.reverse()
        return safe_input(
            {
                "version": version,
                "kind": "pilot",
                "suite": suite,
                "mode": "live",
                "seed": seed,
                "catalog": snapshot(models),
                "effort": effort,
                "jobs": jobs,
                "roles": prompt_digest(suite, version=version),
                "postdoc": ROSTER["kimi"],
                "limits": {
                    **limits(8 * len(jobs), output=16384),
                    "parallel": parallel,
                    **({"draft_review_output": 24576} if version == 8 else {}),
                },
                "sources": {k: {"url": u, "sha256": h} for k, (u, h) in SOURCES.items()},
                "repair": "Strip broken Ques wrapper and label only on problem 5.",
                "policy": "Closed book. No tools, intervention, retries or Professor in these arms.",
                "comparison": "Workshop with two routes, postdoc, parallel build and test, draft and two blind reviews. Separate from the pilot.",
                "grading": "Blind human C/E/A. Missing grades unknown.",
            }
        )
    selected = ("C4", "B3-prob-005")
    extra = {}
    if suite == "firstproof-quotient":
        compact = True
        selected = ("B3-prob-005-quotient",)
        original = cases["B3-prob-005"]
        cases[selected[0]] = restrict_to_quotients(original)
        extra = {
            "suite": suite,
            "scope": "Curator-selected quotient hyperfields only. Outside the full-question score.",
            "parent_sha256": digest(original),
        }
        if councils is not None:
            if councils not in ("F", "R", "both"):
                raise ProblemError("Invalid diagnostic panel")
            extra["councils"] = councils
    elif suite != "firstproof-pilot":
        raise ProblemError("Unknown benchmark suite")
    elif councils is not None:
        raise ProblemError("The full-question evaluation requires all arms")
    if version == 1:
        team = bindings(models, use_muse)
    elif version in (2, 3, 4, 5, 6):
        team = {k: ROSTER[k] for k in (ACTIVE if version == 6 else ("glm", "inkling"))}
        if version in (2, 4):
            team["muse"] = LEGACY_MUSE
        elif version == 5:
            team["deepseek"] = ROSTER["deepseek"]
        elif version == 6:
            team[REFEREE] = ROSTER[REFEREE]
        if not set(team.values()) <= models.keys():
            raise ProblemError("Missing worker in active roster")
    else:
        raise ProblemError("Unknown plan version")
    primary = "kimi" if version == 1 else "deepseek" if version == 6 else "glm"
    for mid in team.values():
        models[mid].options(effort)
    rng = random.Random(seed)
    jobs = []
    for i, case in enumerate(selected):
        order = ["F", "R"] if not i else ["R", "F"]
        for base in ("S-" + primary, "S-inkling"):
            order.insert(rng.randrange(len(order) + 1), base)
        for arm in order:
            if councils and (arm.startswith("S-") or councils not in ("both", arm)):
                continue
            author = primary if arm in ("S-" + primary, "F") else "inkling"
            jobs.append(
                {
                    "id": case + "_" + arm,
                    "case": case,
                    "arm": arm,
                    "problem": cases[case],
                    "sha256": digest(cases[case]),
                    "seats": panel(team, author, use_muse)
                    if version == 1
                    else current_panel(author)
                    if version == 6
                    else historical_panel(team, author),
                }
            )
    reviews = 1 if version == 3 else 2
    council_calls = 3 + reviews + (0 if compact else 1 + reviews)
    count = sum(1 if j["arm"].startswith("S-") else council_calls for j in jobs)
    budget = limits(count, 3600 if compact else 5400, 8192)
    if extra:
        budget = limits(count, 2100, 8192)
    if quick:
        extra["quick"] = True
        budget = limits((1 + reviews) * len(jobs), 1200, 8192, 300)
    budget["parallel"] = parallel
    return safe_input(
        dict(
            version=version,
            kind="pilot",
            mode="live",
            seed=seed,
            jobs=jobs,
            catalog=snapshot(models),
            **extra,
            **({"effort": effort} if effort is not None else {}),
            **({"compact": True} if compact else {}),
            sources={k: {"url": u, "sha256": s} for k, (u, s) in SOURCES.items()},
            repair="Strip broken Ques wrapper and label only. C4 retains PP and slim definitions.",
            baseline=baseline,
            roles=prompt_digest(quick=quick),
            limits=budget,
            policy="closed-book; no tools, human assistance or Professor; no automatic retries",
            comparison="team (GLM and Inkling alternate authors and single blind referees)"
            if version == 3
            else "team (GLM and Inkling alternate authors, Muse reviews)"
            if version in (2, 4)
            else "team (GLM and Inkling alternate authors, DeepSeek reviews)"
            if version == 5
            else "team (DeepSeek and Inkling alternate authors, GLM reviews)"
            if version == 6
            else "author"
            if use_muse
            else "team (Muse unavailable, routes and second referee vary)",
            grading="blind human C/E/A; missing grades unknown; blank zero; failed transport excluded and counted",
        )
    )


def freeze(plan, path: Path):
    save(path, {"digest": digest(plan), "plan": plan})


def validate_plan(path, models, data):
    wrapper = json.loads(path.read_bytes())
    plan = wrapper["plan"]
    fresh = make_plan(
        models,
        data,
        plan["seed"],
        plan["comparison"] == "author",
        effort=plan.get("effort"),
        compact=plan.get("compact", False),
        suite=plan.get("suite", "firstproof-pilot"),
        councils=plan.get("councils"),
        quick=plan.get("quick", False),
        parallel=plan["limits"]["parallel"],
        version=plan["version"],
    )
    if digest(plan) != wrapper["digest"] or fresh != plan:
        raise ProblemError("Changed assignment, source, catalog, prompt or budget. Replan.")
    return plan


def grade(rows):
    """One record per output. Average human ratings within each case first."""
    result = {}
    seen = set()
    for row in rows:
        arm, case = row["arm"], row["case"]
        if (arm, case) in seen:
            raise ProblemError("Duplicate arm and case")
        seen.add((arm, case))
        out = result.setdefault(
            arm,
            {
                "cases": {},
                "blocked": 0,
                "missing": 0,
                "blanks": 0,
                "partial": 0,
                "disputed": 0,
                "wrong_full_claims": 0,
                "graded_only": 0,
            },
        )
        scores = row.get("scores", [])
        if row["status"] == "blocked":
            out["blocked"] += 1
            continue
        if row["status"] == "blank":
            out["blanks"] += 1
            scores = [{"C": 0, "E": 0, "A": 0}]
        if row["status"] == "partial":
            out["partial"] += 1
        if row["status"] == "disputed":
            out["disputed"] += 1
        if not isinstance(scores, list) or not all(isinstance(s, dict) for s in scores):
            raise ProblemError("Expected an array of human grades")
        if not scores:
            out["missing"] += 1
            continue
        for s in scores:
            if any(
                type(s.get(k)) not in (int, float)
                or s[k] not in ((-1, -0.5, 0, 0.5, 1) if k == "C" else (-1, 0, 1))
                for k in "CEA"
            ):
                raise ProblemError("Invalid human grade")
        out["cases"][case] = {k: statistics.mean(s[k] for s in scores) for k in "CEA"}
        if row["status"] != "blank":
            out["graded_only"] += 1
        if row.get("intent") in ("proof", "disproof") and out["cases"][case]["C"] < 0:
            out["wrong_full_claims"] += 1
    for out in result.values():
        values = list(out["cases"].values())
        out["mean"] = {k: statistics.mean(v[k] for v in values) if values else None for k in "CEA"}
        out["correct"] = sum(v["C"] >= 0.5 for v in values)
        out["unanimous"] = sum(v["C"] == 1 for v in values)
        out["denominator"] = len(values)
    return result
