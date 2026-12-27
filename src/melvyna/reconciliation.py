"""Operator-confirmed billing evidence. Never rewrite the provider receipt or release a lock."""

import json
import math
import re
from contextlib import closing

from .credentials import ProblemError
from .storage import Journal, digest, safe_input


def register(sub):
    p = sub.add_parser(
        "reconcile", help="Record an independently verified paid outcome without retrying"
    )
    p.add_argument("id")
    p.add_argument("--run", required=True)
    p.add_argument("--slot", required=True)
    p.add_argument("--billed-usd", type=float, required=True)
    p.add_argument("--reference", required=True, help="Non-secret provider billing reference")


def reconcile(a):
    from .autonomous import ROOT

    source = ROOT / a.id / "state.json"
    if not re.fullmatch("[a-f0-9]{16}", a.id) or not source.is_file():
        raise ProblemError("Unknown campaign")
    state = json.loads(source.read_text(encoding="utf8"))
    if not state["config"].get("institution") or not any(
        r["id"] == a.run and r.get("done") for r in state["runs"]
    ):
        raise ProblemError("Expected a closed stage in an institutional campaign")
    if not math.isfinite(a.billed_usd) or a.billed_usd < 0 or not a.reference.strip():
        raise ProblemError("Expected a nonnegative verified charge and provider reference")
    with closing(Journal(a.run)) as log:
        log.verify()
        row = log.call(a.slot)
        if not row or not row["reserve"]:
            raise ProblemError("Expected a reserved paid request")
        value = safe_input(
            {
                "request": row["request"],
                "billed_usd": a.billed_usd,
                "reference": a.reference,
                "operator_confirmed": True,
            }
        )
        if log.checkpoint("billing/" + a.slot, value) != value:
            raise ProblemError("Billing evidence already recorded")
        print("Billing evidence", digest(value), "recorded. No retry or refund authorized.")


def refresh(state):
    for item in state["runs"]:
        if not item.get("charges"):
            continue
        with closing(Journal(item["id"], readonly=True)) as log:
            for row in log.rows():
                if not row["reserve"]:
                    continue
                proof = log.result("billing/" + row["slot"])
                if not proof or proof["request"] != row["request"]:
                    continue
                item.setdefault("confirmed", {})[row["slot"]] = proof["billed_usd"]
                if row["slot"] in item["uncertain"]:
                    item["uncertain"].remove(row["slot"])
                if proof["billed_usd"] > row["reserve"]:
                    state["paid_stop"] = "Verified charge exceeded ceiling"
