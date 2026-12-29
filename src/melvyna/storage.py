"""Private, append-only provider receipts and content-addressed evidence."""

import hashlib
import json
import os
import re
import sqlite3
import time
import uuid
from pathlib import Path

from .credentials import SENSITIVE, ProblemError, redact

HOME = Path(".melvyn")


def encode(obj):
    return json.dumps(
        obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )


def digest(obj):
    raw = obj if isinstance(obj, bytes) else (obj if isinstance(obj, str) else encode(obj)).encode()
    return hashlib.sha256(raw).hexdigest()


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    temp.write_bytes(data.encode("utf8"))
    os.replace(temp, path)


def save(path, obj):
    write(path, json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def safe_input(value):
    if SENSITIVE.search(encode(value)):
        raise ProblemError("Possible credential in research input")
    return value


class Journal:
    def __init__(self, run_id, home=HOME, *, readonly=False):
        if not re.fullmatch("[a-f0-9]{16}", run_id):
            raise ProblemError("Invalid run ID")
        self.id = run_id
        self.path = home / "runs" / run_id
        if not (self.path / "run.db").is_file():
            raise ProblemError("Run not found")
        database = self.path / "run.db"
        self.db = (
            sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True, timeout=10)
            if readonly
            else sqlite3.connect(database, timeout=10)
        )
        self.db.row_factory = sqlite3.Row
        self.manifest = self.get(self.db.execute("SELECT manifest FROM config").fetchone()[0])
        self.limits = self.manifest["limits"]
        self.unbounded_time = self.limits.get("unbounded_time", False)
        self.deadline = (
            float("inf")
            if self.unbounded_time
            else self.db.execute("SELECT started FROM config").fetchone()[0]
            + self.limits["seconds"]
        )

    @classmethod
    def create(cls, manifest, home=HOME):
        safe_input(manifest)
        run_id = uuid.uuid4().hex[:16]
        path = home / "runs" / run_id
        path.mkdir(parents=True)
        db = sqlite3.connect(path / "run.db")
        db.executescript("""
        CREATE TABLE config(manifest TEXT,started REAL);
        CREATE TABLE calls(slot TEXT PRIMARY KEY, fingerprint TEXT, model TEXT, role TEXT,
          started REAL, finished REAL, status TEXT, request TEXT, receipt TEXT, reserve REAL);
        CREATE TABLE checkpoints(label TEXT PRIMARY KEY, artifact TEXT, at REAL);
        """)
        key = digest(manifest)
        write(path / "objects" / key, encode(manifest))
        db.execute("INSERT INTO config VALUES (?,?)", (key, time.time()))
        db.commit()
        db.close()
        save(path / "manifest.json", manifest)
        return cls(run_id, home)

    def close(self):
        self.db.close()

    def put(self, value):
        raw = encode(safe_input(value))
        key = digest(raw)
        path = self.path / "objects" / key
        if not path.exists():
            write(path, raw)
        return key

    def get(self, key):
        if not re.fullmatch("[0-9a-f]{64}", key):
            raise ProblemError("Invalid artifact ID")
        raw = (self.path / "objects" / key).read_bytes()
        if digest(raw) != key:
            raise ProblemError("Artifact digest mismatch")
        return json.loads(raw)

    def checkpoint(self, label, value):
        artifact = self.put(value)
        with self.db:
            self.db.execute(
                "INSERT OR IGNORE INTO checkpoints VALUES (?,?,?)", (label, artifact, time.time())
            )
        return self.result(label)

    def result(self, label):
        row = self.db.execute("SELECT artifact FROM checkpoints WHERE label=?", (label,)).fetchone()
        return self.get(row[0]) if row else None

    def results(self):
        return {
            r[0]: self.get(r[1]) for r in self.db.execute("SELECT label,artifact FROM checkpoints")
        }

    def rows(self):
        return [dict(row) for row in self.db.execute("SELECT * FROM calls ORDER BY started")]

    def call(self, slot):
        row = self.db.execute("SELECT * FROM calls WHERE slot=?", (slot,)).fetchone()
        return dict(row) if row else None

    def remaining(self):
        return self.limits["calls"] - self.db.execute("SELECT count(*) FROM calls").fetchone()[0]

    def reserve(self, slot, role, request, cost=0):
        fingerprint = digest([self.id, slot, role, request])
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self.db.execute("SELECT * FROM calls WHERE slot=?", (slot,)).fetchone()
            if row:
                if row["fingerprint"] != fingerprint:
                    raise ProblemError("Resume packet changed")
                if not row["receipt"]:
                    raise ProblemError("Pending dispatch needs reconciliation")
                return self.get(row["receipt"])
            used = self.db.execute("SELECT coalesce(sum(reserve),0) FROM calls").fetchone()[0]
            if cost < 0 or used + cost > self.limits.get("usd", 0):
                raise ProblemError("Monetary limit reached")
            if self.remaining() < 1 or time.time() >= self.deadline:
                raise ProblemError("Run budget exhausted")
            if role == "professor":
                count = self.db.execute(
                    "SELECT count(*) FROM calls WHERE role='professor'"
                ).fetchone()[0]
                match = re.fullmatch(r"consult(?:/wave-([2-4]))?", slot)
                if not match:
                    wave = 0
                elif match[1] is None:
                    wave = 1
                else:
                    wave = int(match[1])
                if not match or wave != count + 1 or wave > self.manifest.get("professor_waves", 1):
                    raise ProblemError("Professor wave is outside the approved sequence")
            if (
                self.db.execute("SELECT count(*) FROM calls WHERE status='pending'").fetchone()[0]
                >= self.limits["parallel"]
            ):
                raise ProblemError("Pending requests occupy concurrency limit")
            if role == "sol" and self.manifest.get("adaptive_context"):
                claims = self.path.parents[1] / "consultations"
                claims.mkdir(exist_ok=True)
                lock_path = claims / ("sol." + digest(request))
                owner = self.id + "/" + slot
                try:
                    with lock_path.open("x", encoding="ascii") as lock:
                        lock.write(owner)
                except FileExistsError:
                    if lock_path.read_text(encoding="ascii") != owner:
                        raise ProblemError("Sol request already reserved") from None
            if self.manifest.get("kind") == "standalone" and cost:
                # A fresh CLI invocation must not repurchase an interrupted prompt.
                claims = self.path.parents[1] / "consultations"
                claims.mkdir(exist_ok=True)
                key = digest([request["model"], self.manifest["jobs"][0]["problem"]])
                lock_path = claims / ("standalone." + key)
                try:
                    with lock_path.open("x", encoding="ascii") as handle:
                        handle.write(self.id)
                except FileExistsError:
                    owner = lock_path.read_text(encoding="ascii")
                    if not re.fullmatch("[a-f0-9]{16}", owner):
                        raise ProblemError("Unresolved standalone reservation") from None
                    raise ProblemError(
                        f"Prompt already reserved. Use melvyna report {owner}"
                    ) from None
            elif role == "professor":
                # A second run must not spend again on the same exact problem.
                claims = self.path.parents[1] / "consultations"
                claims.mkdir(exist_ok=True)
                key = digest(self.manifest["jobs"][0]["problem"])
                lock_path = claims / key
                if self.manifest.get("branch_consultation"):
                    from .threads import lock_branch

                    lock_branch(self, claims, key)
                    lock_path = claims / (key + "." + digest(self.manifest["blocker"]["question"]))
                elif "feedback_comparison" in self.manifest:
                    owner = self.manifest["feedback_comparison"]
                    if not (
                        self.manifest.get("professor_mode") == "feedback"
                        and self.manifest.get("professor_waves") == 1
                        and self.manifest.get("allow_openai") is True
                        and lock_path.is_file()
                        and lock_path.read_text(encoding="ascii") == owner
                    ):
                        raise ProblemError(
                            "Expected the original consultation owner and feedback only"
                        )
                    prior = Journal(owner, self.path.parents[1])
                    try:
                        prior.verify()
                        call = prior.call("consult")
                        retry = prior.result("professor-retry-result") or {}
                        if (
                            prior.manifest.get("professor_mode", "research") != "research"
                            or digest(prior.manifest["jobs"][0]["problem"]) != key
                            or not call
                            or call["role"] != "professor"
                            or not (
                                call["status"] == "ok"
                                or retry.get("receipt", {}).get("status") == "ok"
                            )
                        ):
                            raise ProblemError("Expected a completed research consultation")
                    finally:
                        prior.close()
                    lock_path = claims / (key + ".feedback")
                try:
                    with lock_path.open("x", encoding="ascii") as lock:
                        lock.write(self.id)
                except FileExistsError:
                    if lock_path.read_text(encoding="ascii") != self.id:
                        raise ProblemError(
                            "A consultation is already reserved for this problem"
                        ) from None
            self.db.execute(
                "INSERT INTO calls VALUES (?,?,?,?,?,NULL,'pending',?,NULL,?)",
                (slot, fingerprint, request["model"], role, time.time(), self.put(request), cost),
            )

    def finish(self, slot, receipt):
        sanitized = json.loads(redact(encode(receipt)))
        key = self.put(sanitized)
        with self.db:
            update = self.db.execute(
                "UPDATE calls SET finished=?,status=?,receipt=? WHERE slot=? AND status='pending'",
                (time.time(), sanitized["status"], key, slot),
            )
            if update.rowcount != 1:
                raise ProblemError("Invalid receipt transition")
        return sanitized

    def verify(self):
        if digest(self.manifest) != self.db.execute("SELECT manifest FROM config").fetchone()[0]:
            raise ProblemError("Manifest changed during run")
        for row in self.rows():
            request = self.get(row["request"])
            if digest([self.id, row["slot"], row["role"], request]) != row["fingerprint"]:
                raise ProblemError("Request fingerprint mismatch")
            if request["model"] != row["model"]:
                raise ProblemError("Dispatch model mismatch")
            if row["receipt"]:
                receipt = self.get(row["receipt"])
                if receipt["status"] != row["status"] or row["finished"] is None:
                    raise ProblemError("Receipt metadata mismatch")
            elif row["status"] != "pending" or row["finished"] is not None:
                raise ProblemError("Missing receipt")
        self.results()
