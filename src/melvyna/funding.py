"""Freeze independent upper bounds. Never recycle reservations on missing usage."""

import math
from decimal import Decimal

from .credentials import ProblemError
from .providers import PROFESSOR_MAX, SOL_OUTPUT

PAID_INPUT = 96000


def usd(value):
    """Compare the decimal amounts recorded in JSON without floating-point slack."""
    amount = Decimal(str(value))
    if not amount.is_finite():
        raise ProblemError("Expected a finite USD amount")
    return amount


def allocation(a, *, opening=0):
    if not 1 <= a.professor_waves <= 100 or (a.professor_waves != 1 and not a.price_ceiling):
        raise ProblemError("Choose 1–100 campaign waves with Professor rates")
    if not a.allow_openai:
        if a.sol_usd is not None or a.professor_usd is not None:
            raise ProblemError("Allocations require OpenAI authorization")
        return {}

    def cost(rates, output):
        if not rates:
            return 0
        value = (usd(rates[0]) * PAID_INPUT + usd(rates[1]) * output) / 1_000_000
        if not math.isfinite(value) or value <= 0:
            raise ProblemError("Unusable rate ceiling")
        return value

    p = cost(a.price_ceiling, PROFESSOR_MAX)
    s = cost(a.sol_price_ceiling, SOL_OUTPUT)
    for amount, price in ((a.sol_usd, s), (a.professor_usd, p)):
        if amount is not None and (not price or not math.isfinite(amount) or amount <= 0):
            raise ProblemError("Allocations require positive finite amounts and matching rates")
    p_cap, s_cap = usd(a.professor_usd or 0), usd(a.sol_usd or 0)
    exchange_cap = usd(a.usd) - usd(opening)
    if p_cap + s_cap > exchange_cap:
        raise ProblemError("Combined allocations exceed --usd")
    requested = a.professor_waves if p else 0
    waves = requested
    while waves and (
        waves * p > (p_cap or (exchange_cap - s_cap))
        or waves * 3 * s > (s_cap or (exchange_cap - (p_cap or waves * p)))
    ):
        waves -= 1
    if (p and not waves) or (not p and 2 * s > (s_cap or exchange_cap)):
        raise ProblemError(
            f"Insufficient allocation. One exchange needs USD {p + (3 if p else 2) * s:.6f}"
        )
    professor = p_cap or waves * p
    sol = (s_cap or exchange_cap - professor) if s else 0
    return {
        "requested": requested,
        "waves": waves,
        "professor": float(professor),
        "sol": float(sol),
        "professor_cost": float(p),
        "sol_cost": float(s),
        "input_bytes": PAID_INPUT,
    }


def plan(cfg, runs, *, eligible=True):
    if not cfg["flags"]:
        return cfg
    b = cfg["funding"]
    used = {
        role: sum(usd(r.get("charges", {}).get(role, 0)) for r in runs)
        for role in ("professor", "sol")
    }
    remaining = usd(cfg["usd"]) - sum(usd(r["reserved"]) for r in runs)
    n = b["waves"] - sum(r.get("professor_calls", 0) for r in runs)
    p, s = usd(b["professor_cost"]), usd(b["sol_cost"])
    available = usd(b["sol"]) - used["sol"]
    paid = (
        eligible
        and n > 0
        and p <= usd(b["professor"]) - used["professor"]
        and available >= 3 * s
        and remaining >= p + 3 * s
    )
    # Protect every still-affordable complete wave. A partly consumed Sol
    # allocation may leave fewer than three slots for the last intended wave.
    protected = n
    if cfg.get("informed") and s:
        protected = min(n, int(available // (3 * s)))
    if not paid and (not s or available < (2 + 3 * protected) * s or remaining < 2 * s):
        return None
    flags = ["--allow-openai", "--usd", str(remaining)]
    for key, enabled in (("--price-ceiling", paid), ("--sol-price-ceiling", s)):
        if enabled:
            i = cfg["flags"].index(key)
            flags.extend(cfg["flags"][i : i + 3])
    return {**cfg, "flags": flags}


def supervision_batches(cfg, runs):
    """Only use surplus after protecting the opening and every affordable complete wave."""
    b = cfg["funding"]
    p, s = usd(b["professor_cost"]), usd(b["sol_cost"])
    if not s:
        return 0
    unspent = usd(cfg["usd"]) - sum(usd(r["reserved"]) for r in runs)
    if not any(r["stage"] == "opening" for r in runs):
        unspent -= usd(cfg.get("opening_usd", 0))
    available = usd(b["sol"]) - sum(usd(r.get("charges", {}).get("sol", 0)) for r in runs)
    n = b["waves"] - sum(r.get("professor_calls", 0) for r in runs)
    protected = min(n, int(available // (3 * s)), int(unspent // (p + 3 * s)))
    surplus = min(available - protected * 3 * s, unspent - protected * (p + 3 * s))
    return max(0, int(surplus // (3 * s)))
