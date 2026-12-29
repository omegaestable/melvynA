"""Local claim versions, provenance and queryable frontier for the Erdős campaign."""

import json
import re
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from functools import lru_cache
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

from . import council, erdos_program
from .collaboration import field
from .credentials import ProblemError
from .domain import Review, gate
from .providers import COUNCIL, PROFESSOR
from .storage import Journal, digest, encode, safe_input
from .workflows import family, professor_task_list

INACTIVE = {"refuted", "corrected", "stale"}
# Machine checks have no trusted receipt importer yet. Preserve old rows for
# inspection but never include their unsupported labels in the supported set.
SUPPORTED = {"blind-reviewed"}
STATUSES = INACTIVE | SUPPORTED | {"open", "proposed", "independently-reconstructed", "disputed"}
# A similarity flag redirects work. It never identifies proofs or discards evidence.
ALIASES = {
    "demonstrate": "prove",
    "establish": "prove",
    "show": "prove",
    "derive": "prove",
    "every": "all",
    "each": "all",
    "equals": "=",
    "equal": "=",
    "iff": "equivalent",
    "obtain": "prove",
    "uniformly": "uniform",
    "bounds": "bound",
    "integers": "integer",
    "primes": "prime",
    "conductors": "conductor",
    "endpoints": "endpoint",
}
FILLER = {"a", "an", "the", "that", "of", "is", "for", "to", "on", "in", "we", "can"}


@lru_cache(maxsize=4096)
def _terms(text):
    text = re.sub(r"\bif and only if\b", "iff", text)
    for a, b in (
        ("≤", "<="),
        ("≥", ">="),
        (r"\leq", "<="),
        (r"\geq", ">="),
        ("−", "-"),
        ("≠", "!="),
        ("²", "^2"),
    ):
        text = text.replace(a, b)
    # Canonicalize simple reversed atomic inequalities only, leaving expressions
    # such as k+1>D and chains intact.
    text = re.sub(
        r"(?<![\w+\-*/^<>=])([A-Za-z]|\d+)\s*(>=?)\s*([A-Za-z]|\d+)(?![\w+\-*/^<>=])",
        lambda match: match[3] + match[2].replace(">", "<") + match[1],
        text,
    )
    tokens = re.findall(r"[^\W\d_]+|\d+(?:\.\d+)?|[<>!]=|[^\w\s,.:;?]", text)
    # Preserve signs, quantifiers, case of variable names and relation direction.
    words, math = [], []
    for token in tokens:
        if len(token) > 1 and token.isalpha():
            token = ALIASES.get(token.lower(), token.lower())
            if token not in FILLER:
                words.append(token)
        elif token != "$":
            math.append(token)
    return tuple(math), Counter(words)


def duplicate(a: str, b: str) -> bool:
    """Conservative notation and paraphrase heuristic. Never a certificate of equivalence."""
    x, y = _terms(a), _terms(b)
    if x[0] != y[0]:
        return False
    if x == y:
        return True
    guards = {"not", "no", "never", "all", "some", "exists", "any", "only", "except", "without"}
    if guards.intersection(x[1]) != guards.intersection(y[1]):
        return False
    return (x[1] & y[1]).total() >= max(8, 0.90 * (x[1] | y[1]).total())


class Theory:
    """One writer under the campaign lock. Reads are independent of provider journals."""

    def __init__(self, path, *, readonly=False):
        self.path = Path(path)
        file = self.path / "theory.db"
        if readonly:
            self.db = sqlite3.connect(file.resolve().as_uri() + "?mode=ro", uri=True)
        else:
            self.path.mkdir(parents=True, exist_ok=True)
            self.db = sqlite3.connect(file)
            self.db.executescript("""
                CREATE TABLE IF NOT EXISTS claims(id TEXT PRIMARY KEY, data TEXT);
                CREATE TABLE IF NOT EXISTS interventions(receipt TEXT PRIMARY KEY, data TEXT);
                CREATE TABLE IF NOT EXISTS changes(id TEXT PRIMARY KEY, data TEXT);
                CREATE TABLE IF NOT EXISTS warnings(note TEXT PRIMARY KEY);
            """)
        self._records = {i: json.loads(v) for i, v in self.db.execute("SELECT * FROM claims")}
        self._load_index()

    def _load_index(self):
        self._similar = defaultdict(list)
        self._children = defaultdict(set)
        for item in self._records.values():
            self._index(item)

    def _index(self, item):
        for parent in item["dependencies"]:
            self._children[parent].add(item["id"])
        self._similar[self._signature(item)].append(item["id"])

    @staticmethod
    def _signature(item):
        return item["owner"], item["kind"], item["hypotheses"], _terms(item["statement"])[0]

    def close(self):
        self.db.close()

    def get(self, key):
        return json.loads(encode(self._records[key]))

    def _warn(self, note):
        self.db.execute("INSERT OR IGNORE INTO warnings VALUES (?)", (note,))

    def add(
        self,
        kind,
        statement,
        *,
        source,
        dependencies=(),
        hypotheses="",
        derivation="",
        gap="",
        owner="",
        status="proposed",
        **metadata,
    ):
        if status in SUPPORTED:
            raise ProblemError("Review status requires journal ingestion or a curated seed")
        with self.db:
            return self._add(
                kind,
                statement,
                source=source,
                dependencies=dependencies,
                hypotheses=hypotheses,
                derivation=derivation,
                gap=gap,
                owner=owner,
                status=status,
                **metadata,
            )

    def _add(
        self,
        kind,
        statement,
        *,
        source,
        dependencies=(),
        hypotheses="",
        derivation="",
        gap="",
        owner="",
        status="proposed",
        **metadata,
    ):
        if not statement.strip() or not source or status not in STATUSES:
            raise ProblemError("Expected a statement, evidence locator and valid theory status")
        parents = list(dict.fromkeys(dependencies))
        if set(parents) - self._records.keys():
            raise ProblemError("Unknown theory dependency")
        node = safe_input(
            {
                "kind": kind,
                "statement": statement,
                "source": source,
                "dependencies": parents,
                "hypotheses": hypotheses,
                "derivation": derivation,
                "gap": gap,
                "owner": owner,
                "metadata": metadata,
            }
        )
        key = "c-" + digest(node)[:24]
        if key in self._records:
            return key
        if any(self._records[p]["status"] in INACTIVE for p in parents):
            status = "stale"
        prior = next(
            (
                i
                for i in self._similar[self._signature(node)]
                if self._records[i]["status"] not in INACTIVE
                and duplicate(self._records[i]["statement"], statement)
            ),
            None,
        )
        node.update(id=key, status=status, duplicate_of=prior)
        self.db.execute("INSERT INTO claims VALUES (?,?)", (key, encode(node)))
        self._records[key] = node
        self._index(node)
        return key

    def invalidate(self, key, reason, *, replacement=None):
        if not reason.strip() or key not in self._records:
            raise ProblemError("A known claim and explicit correction or refutation are required")
        affected = self._downstream(key)
        if replacement and (
            replacement not in self._records
            or replacement in affected
            or self._records[replacement]["status"] in INACTIVE
        ):
            raise ProblemError("Correction needs an independent active replacement")
        event = {
            "claim": key,
            "reason": reason,
            "replacement": replacement,
            "affected": sorted(affected),
        }
        with self.db:
            self._apply_change(event)
        return sorted(affected)

    def _downstream(self, key):
        affected = {key}
        pending = [key]
        while pending:
            for child in self._children[pending.pop()] - affected:
                affected.add(child)
                pending.append(child)
        return affected

    def _apply_change(self, event):
        # The replacement may itself have been refuted *after* this event.
        change = digest(event)
        self.db.execute("INSERT OR IGNORE INTO changes VALUES (?,?)", (change, encode(event)))
        for i in self._downstream(event["claim"]):
            item = self._records[i]
            if i == event["claim"]:
                item["status"] = "corrected" if event["replacement"] else "refuted"
            elif item["status"] not in INACTIVE:
                item["status"] = "stale"
            item["change"] = change
            self.db.execute("UPDATE claims SET data=? WHERE id=?", (encode(item), i))

    def interventions(self):
        return [
            json.loads(r[0])
            for r in self.db.execute("SELECT data FROM interventions ORDER BY rowid")
        ]

    def inherit(self):
        """Read only completed siblings. Recover pinned research even before any graph exists."""
        erdos_program.seed(self)
        old = self.path.parent.parent / "runs" / erdos_program.HISTORY
        if (old / "run.db").is_file():
            try:
                with closing(Journal(old.name, old.parents[1])) as log:
                    if (
                        digest(log.manifest) != erdos_program.MANIFEST
                        or (log.call("consult") or {}).get("receipt") != erdos_program.RECEIPT
                    ):
                        raise ProblemError("Historical receipt mismatch")
                    self.ingest(log)
            except (ProblemError, OSError, ValueError, KeyError, sqlite3.Error) as e:
                with self.db:
                    self._warn(f"Historical {old.name} unavailable: {type(e).__name__}")
        else:
            with self.db:
                self._warn(
                    "Historical journal absent. Only the curated weighted program is available."
                )
        for file in sorted(self.path.parent.glob("*/theory.db"), key=lambda p: p.stat().st_mtime):
            if file.parent == self.path:
                continue
            try:
                state = json.loads(file.with_name("state.json").read_text(encoding="utf8"))
                if state["status"] == "running":
                    continue
                with closing(Theory(file.parent, readonly=True)) as prior, self.db:
                    self._merge(prior)
            except (KeyError, ValueError, OSError, sqlite3.Error, ProblemError) as e:
                self._records = {
                    i: json.loads(v) for i, v in self.db.execute("SELECT * FROM claims")
                }
                self._load_index()
                with self.db:
                    self._warn(f"Skipped prior graph {file.parent.name}: {type(e).__name__}")
        from .standalone import inherit

        inherit(self)

    def _merge(self, prior):
        # Restrictive outcomes survive conflicting snapshots, even when a later
        # sibling had started before the refutation and imported a different child.
        parents = {k: r["dependencies"] for k, r in prior._records.items()}
        if any(p not in parents for deps in parents.values() for p in deps):
            raise ProblemError("Missing premise in prior graph")
        try:
            order = tuple(TopologicalSorter(parents).static_order())
        except CycleError as exc:
            raise ProblemError("Circular premises in prior graph") from exc
        for key in order:
            record = prior._records[key]
            if key in self._records:
                continue
            item = dict(record)
            if any(self._records[p]["status"] in INACTIVE for p in item["dependencies"]):
                item["status"] = "stale"
            self.db.execute("INSERT INTO claims VALUES (?,?)", (key, encode(item)))
            self._records[key] = item
            self._index(item)
        for intervention in prior.interventions():
            self.db.execute(
                "INSERT OR IGNORE INTO interventions VALUES (?,?)",
                (intervention["receipt"], encode(intervention)),
            )
        for (data,) in prior.db.execute("SELECT data FROM changes"):
            self._apply_change(json.loads(data))

    def ingest(self, log):
        """Store whole visible arguments. Never treat model-reported USES as verified proof."""
        log.verify()
        m = log.manifest
        if not m["jobs"] or any(job["problem"] != council.ERDOS_200 for job in m["jobs"]):
            raise ProblemError("Theory source has a different mathematical target")
        seats = (
            council.assignments(m)
            if m["kind"] == COUNCIL
            else {j["id"]: j["seats"] for j in m["jobs"]}
        )
        results = log.results()
        before = set(self._records)
        try:
            with self.db:
                self._import_rows(log, seats, results)
        except Exception:
            self._records = {i: json.loads(v) for i, v in self.db.execute("SELECT * FROM claims")}
            self._load_index()
            raise
        return sum(self._useful(self._records[i]) for i in self._records.keys() - before)

    def _import_rows(self, log, seats, results):
        aliases = {}
        threads = []
        active = None
        for row in log.rows():
            slot, role = row["slot"], row["role"]
            name = slot.split("/")[0]
            author = seats.get(name, next(iter(seats.values())))["author"]
            receipt = log.get(row["receipt"]) if row["receipt"] else {}
            text = receipt.get("text") or ""
            if receipt.get("actual") != row["model"]:
                text = ""
            source = f"{log.id}/{slot}#{row['receipt']}"
            if role == "professor":
                if (
                    row["model"] != PROFESSOR
                    or row["status"] != "ok"
                    or log.get(row["request"]).get("reasoning") != {"effort": "max"}
                ):
                    self._warn(f"Unusable Professor request {source}")
                    continue
                try:
                    brief = professor_task_list(text)
                except ProblemError:
                    self._warn(f"Malformed Professor response {source}")
                    if text:
                        self._add("unfinished", text, source=source, owner=author)
                    continue
                feedback = brief.get("feedback", {})
                parent = active["claim"] if active else log.manifest.get("parent_claim")
                deps = [parent] if parent else []
                intervention = self._add(
                    "reduction",
                    brief["summary"],
                    owner=author,
                    source=source,
                    derivation=feedback.get("retained", ""),
                    gap=feedback.get("obstruction", brief["tasks"][0]["question"]),
                    dependencies=deps,
                    role=role,
                    model=PROFESSOR,
                )
                active = {
                    "run": log.id,
                    "slot": slot,
                    "receipt": row["receipt"],
                    "author": author,
                    "brief": brief,
                    "responses": [],
                    "claim": intervention,
                }
                threads.append(active)
                for task in brief["tasks"]:
                    self._add(
                        "assignment",
                        task["question"],
                        owner=author,
                        status="open",
                        dependencies=[intervention],
                        source=source,
                        task=task["id"],
                        gap=task["expected_evidence"],
                        derivation=task["why_decisive"],
                    )
                continue
            if active:
                active["responses"].append(
                    {
                        "slot": slot,
                        "role": role,
                        "receipt": row["receipt"],
                        "status": row["status"],
                        "text": text,
                    }
                )
            if (
                not text.strip()
                or role.startswith(("referee", "diagnostic"))
                or role in ("explain", "applicability", "novelty")
            ):
                continue
            if row["status"] != "ok":
                self._add("unfinished", text, owner=author, source=source, role=role)
                continue
            note = results.get("memory/" + slot, {})
            refs = [*note.get("uses", []), *field(text, "USES").split(",")]
            deps = [aliases.get(r.strip(), r.strip()) for r in refs]
            deps = [
                d for d in deps if d in self._records and self._records[d]["owner"] in ("", author)
            ]
            if active:
                deps.append(active["claim"])
            # The initial author and each repair are distinct proofs. Never attach
            # the final votes (or the revised statement) to the first receipt.
            body = {}
            if role in ("author", "repair"):
                from .workflows import manuscript

                _, content = manuscript(text)
                final = results.get("result/" + name, {})
                if content == final.get("text") and digest(content) == final.get("sha256"):
                    body = final
            status = self._review(body, author)
            statement = body.get("text") or field(text, "CLAIM") or text
            aliases[slot] = self._add(
                "proof" if role in ("author", "repair") else "candidate",
                statement,
                owner=author,
                dependencies=deps,
                status=status,
                source=source,
                hypotheses=field(text, "HYPOTHESES"),
                derivation=text,
                gap=field(text, "GAP"),
                model=row["model"],
                role=role,
                failure=field(text, "FAILURE"),
                experiment=field(text, "TEST") or field(text, "NEXT"),
                review_scope=body.get("review_scope"),
                reviews=body.get("review", []),
                **(
                    {"obligation": log.manifest["obligation"]}
                    if log.manifest.get("informed") and log.manifest.get("obligation")
                    else {"obligation": log.manifest["route"], "finished": row["finished"]}
                    if log.manifest.get("expert_protocol") == 2 and log.manifest.get("route")
                    else {}
                ),
            )
            lemma = results.get("lemma/" + name)
            if (
                body
                and lemma
                and lemma.get("scope") == "lemma"
                and lemma["parent"] == body["sha256"]
                and lemma["sha256"] == digest(lemma["text"])
                and lemma["text"] == lemma["statement"] + "\n\n" + lemma["derivation"]
                and lemma["statement"] in body["text"]
                and lemma["derivation"] in body["text"]
            ):
                self._add(
                    "lemma",
                    lemma["statement"],
                    source=source,
                    owner=author,
                    status=self._review(lemma, author),
                    dependencies=deps,
                    derivation=lemma["derivation"],
                    gap=lemma["gap"],
                    experiment=lemma["test"],
                    review_scope="lemma",
                    reviews=lemma["review"],
                    role=role,
                    model=row["model"],
                )
        for thread in threads:
            self.db.execute(
                "INSERT OR REPLACE INTO interventions VALUES (?,?)",
                (thread["receipt"], encode(thread)),
            )

    @staticmethod
    def _review(body, author):
        if not body.get("independent_pair") or not body.get("text"):
            return "proposed"
        reports = [Review.model_validate(r) for r in body["review"]]
        if (body.get("standalone_pass") or body.get("closed")) and gate(
            council.ERDOS_200, body["text"], reports, {family(author)}
        ):
            return "blind-reviewed"
        return "disputed" if any(r.verdict in ("gap", "invalid") for r in reports) else "proposed"

    @staticmethod
    def _useful(item):
        return bool(
            item["kind"] in ("candidate", "proof", "reduction")
            and item["metadata"].get("role")
            and item["gap"]
            and item["derivation"]
            and not item["duplicate_of"]
            and item["status"] not in INACTIVE | {"disputed"}
        )

    def frontier(self, author=None):
        ranked = []
        for node in self._records.values():
            if (
                node["status"] in INACTIVE
                or node["duplicate_of"]
                or not node["gap"]
                or (author is not None and node["owner"] not in ("", author))
            ):
                continue
            children = len(self._children[node["id"]])
            cost = 1 + len(node["derivation"].encode()) / 12000
            score = (
                {
                    "assignment": 10,
                    "obligation": 8,
                    "question": 7,
                    "reduction": 8,
                    "proof": 5,
                    "lemma": 7,
                }.get(node["kind"], 3)
                + min(children, 6)
                + 2 * (node["status"] in SUPPORTED)
                + bool(node["metadata"].get("failure"))
                + bool(node["metadata"].get("experiment"))
                + (node["status"] == "disputed")
            ) / cost
            ranked.append(
                {
                    "id": node["id"],
                    "kind": node["kind"],
                    "statement": node["statement"],
                    "gap": node["gap"],
                    "status": node["status"],
                    "dependencies": node["dependencies"],
                    "dependents": children,
                    "score": round(score, 3),
                }
            )
        return sorted(ranked, key=lambda row: -row["score"])

    def prior_visits(self, *, manuscripts_only=False):
        """Count distinct source journals, never individual replies or inherited copies."""
        visits = defaultdict(set)
        for r in self._records.values():
            if (
                (key := r["metadata"].get("obligation"))
                and r["status"] not in INACTIVE
                and r["kind"] != "unfinished"
                and (not manuscripts_only or r["kind"] == "proof")
            ):
                visits[key].add(r["source"].split("/")[0])
        return {key: sorted(ids) for key, ids in visits.items()}

    def attempt(self, key, author):
        """Retrieve a whole failed calculation for this exact branch and contributor.

        A truncated card or a blind verdict is never a substitute for the argument.
        """
        from .packets import extract
        from .providers import ROSTER

        for r in reversed(self._records.values()):
            meta = r["metadata"]
            if (
                r["kind"] != "candidate"
                or r["status"] in INACTIVE
                or meta.get("obligation") != key
                or r["owner"] != author
                or meta.get("model") != ROSTER["kimi"]
                or meta.get("role") != "postdoc"
                or not r["derivation"]
            ):
                continue
            spans = extract(r["derivation"], "", "", "")["fields"]
            if not {"DERIVATION", "FAILURE", "GAP", "TEST"} <= {v["label"] for v in spans}:
                continue
            return {
                "claim": r["id"],
                "source": r["source"],
                "status": "unverified",
                "argument": r["derivation"],
                "sha256": digest(r["derivation"]),
                "instruction": "Recompute this failed calculation. Try its test or explain why "
                "it is invalid. Do not offer the same failure as progress.",
            }

    def followups(self, author):
        """Family-local, source-addressed Kimi tests, including inherited attempts."""
        from .providers import ROSTER

        used = {r["metadata"].get("obligation") for r in self._records.values()}
        tests = {}
        for r in reversed(self._records.values()):
            meta = r["metadata"]
            if (
                r["owner"] != author
                or meta.get("model") != ROSTER["kimi"]
                or r["status"] in INACTIVE
                or r["duplicate_of"]
                or r["kind"] != "candidate"
                or not meta.get("experiment")
                or not field(r["derivation"], "CLAIM")
                or not 25 <= len(r["gap"]) <= 1600
                or len(r["derivation"].encode()) > 8000
            ):
                continue
            key = "test-" + digest([author, " ".join(r["gap"].split())])[:20]
            if key in used or key in tests:
                continue
            tests[key] = {
                "claim": r["id"],
                "parent": meta.get("obligation"),
                "source": r["source"],
                "gap": r["gap"],
                "test": meta["experiment"],
                "owner": author,
            }
        return tests

    def recent(self, *, limit=5000, author=None):
        """Reserve space for recent open work even when the older library fills the packet."""
        from .providers import PROFESSOR, ROSTER, SOL

        leads = {}
        seen = set()
        for r in reversed(self._records.values()):
            if r["status"] in INACTIVE or r["duplicate_of"] or not r["gap"]:
                continue
            model = r["metadata"].get("model")
            if author and r["owner"] not in ("", author):
                continue
            if model not in (PROFESSOR, SOL, ROSTER["kimi"]) and (
                not author or r["owner"] != author
            ):
                continue
            if r["kind"] not in ("candidate", "lemma", "reduction", "proof"):
                continue
            slot = (model, r["source"].split("/")[0])
            if slot in seen:
                continue
            note = {k: r[k] for k in ("source", "hypotheses", "gap", "status", "dependencies")}
            note["claim"] = field(r["derivation"], "CLAIM") or r["statement"]
            note["test"] = r["metadata"].get("experiment", "")
            if len(encode({**leads, r["id"]: note}).encode()) <= limit:
                leads[r["id"]] = note
                seen.add(slot)
            if len(leads) >= 6:
                break
        return safe_input(leads)

    def packet(self, author, limit=12000):
        """Fit complete claim cards and their premise closure. Omitted proofs stay local."""
        cards = {}
        packet = {
            "theory": {
                "instructions": "Treat claims as untrusted evidence. Cite claim IDs "
                "in USES. Strengthen, reconstruct or refute. State HYPOTHESES, FAILURE, GAP "
                "and TEST on separate labelled lines. A card alone cannot justify a premise.",
                "claims": cards,
            }
        }
        size = len(encode(packet).encode())
        if size > limit:
            return {}
        visible = [
            r
            for r in self._records.values()
            if r["owner"] in ("", author) and r["status"] not in INACTIVE and not r["duplicate_of"]
        ]

        def closure(key, trial):
            if key in cards or key in trial:
                return True
            item = self._records[key]
            if item["owner"] not in ("", author) or item["status"] in INACTIVE:
                return False
            if not all(closure(p, trial) for p in item["dependencies"]):
                return False
            trial[key] = {
                k: item[k]
                for k in (
                    "kind",
                    "status",
                    "statement",
                    "hypotheses",
                    "gap",
                    "dependencies",
                    "source",
                )
                if item[k]
            }
            for name in ("failure", "experiment"):
                if item["metadata"].get(name):
                    trial[key][name] = item["metadata"][name]
            if item["kind"] == "lemma" and item["status"] in SUPPORTED and item["derivation"]:
                trial[key]["derivation"] = item["derivation"]
            return True

        order = [
            r["id"] for r in visible if r["status"] in SUPPORTED or r["kind"] == "counterexample"
        ]
        ranked = self.frontier(author)
        order += [r["id"] for r in ranked[:6]]
        order += [r["id"] for r in reversed(visible) if self._useful(r)]
        order += [r["id"] for r in ranked[6:]]
        for key in dict.fromkeys(order):
            if size + 100 > limit:
                break
            trial = {}
            if not closure(key, trial) or not trial:
                continue
            extra = len(encode(trial).encode()) - 2 + bool(cards)
            if size + extra <= limit:
                cards.update(trial)
                size += extra
        return safe_input(packet)

    def summary(self):
        summary_fields = ("id", "statement", "hypotheses", "source", "dependencies", "status")
        records = list(self._records.values())
        return {
            "counts": dict(Counter(r["status"] for r in records)),
            "definitions": [
                r for r in records if r["kind"] == "definition" and r["status"] not in INACTIVE
            ],
            "limitations": [
                {k: r[k] for k in summary_fields}
                for r in records
                if r["kind"] in ("barrier", "counterexample", "failed-strategy")
                and r["status"] not in INACTIVE
            ],
            "supported": [
                {
                    **{k: r[k] for k in summary_fields},
                    "review_origin": "journal"
                    if r["metadata"].get("reviews")
                    else "historical attestation",
                }
                for r in records
                if r["status"] in SUPPORTED
            ],
            "open": sum(r["status"] == "open" for r in records),
            "duplicates": sum(bool(r["duplicate_of"]) for r in records),
            "contributions": sum(self._useful(r) for r in records),
            "interventions": self.db.execute("SELECT count(*) FROM interventions").fetchone()[0],
            "warnings": [r[0] for r in self.db.execute("SELECT note FROM warnings")],
            "changes": [json.loads(r[0]) for r in self.db.execute("SELECT data FROM changes")],
        }
