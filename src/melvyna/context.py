"""Request byte accounting and reversible mathematical handoffs."""

import re

from .collaboration import HandoffFull
from .storage import digest, encode


def request_bytes(request):
    """Exact UTF-8 size of the serialized body. This isn't a tokenizer."""
    return len(encode(request).encode())


def worker_output(s, model, output=None):
    """One reservation for packet selection, preflight and the actual request."""
    requested = s.cap["output"] if output is None else output
    window = s.models[model].context_window
    # Keep at least a quarter of small windows for a usable response.
    reserve = min(s.cap["input"], max(0, 3 * window // 4 - 128))
    return min(requested, max(1, window - reserve - 128))


def worker_limit(s, model, output=None):
    window = s.models[model].context_window
    available = window - worker_output(s, model, output)
    if s.manifest.get("adaptive_context"):
        # Charge every wire byte as a token, plus chat framing.
        return max(0, available - 128)
    return min(available, s.cap["input"])


def paid_limit(s, model, output):
    window = s.manifest.get("paid_windows", {}).get(model)
    ceiling = s.cap["input"]
    return min(ceiling, max(0, window - output - 128)) if window else ceiling


def lemma_packets(brief):
    """Require explicit boundaries. Never infer mathematical scope from prose."""
    feedback = brief.get("feedback", {})
    proof = feedback.get("retained", "")
    parts = re.split(r"(?m)(?=^LEMMA [A-Za-z0-9._-]+:)", proof)
    if not 2 <= len(parts) - 1 <= 4:
        raise HandoffFull("Unsplit derivation needs explicit self-contained LEMMA boundaries")
    common, *lemmas = parts
    result = []
    for i, lemma in enumerate(lemmas, 1):
        result.append(
            {
                **brief,
                "feedback": {**feedback, "retained": common + lemma},
                "partition": {
                    "part": i,
                    "total": len(lemmas),
                    "source": digest(brief),
                    "scope": "Check this lemma alone. Flag any missing premise. Do not assume siblings.",
                },
            }
        )
    # Verify exact reconstruction, including whitespace and mathematical punctuation.
    restored = common + "".join(p["feedback"]["retained"][len(common) :] for p in result)
    if restored != proof:
        raise HandoffFull("Lossless lemma partition failed")
    return result


def focused_memory(memory, evidence):
    """Remove only uncited background cards, keeping each cited premise closure verbatim."""
    theory = memory.get("theory", {})
    cards = theory.get("claims", {})
    if not cards:
        return memory
    background = {key: value for key, value in memory.items() if key != "theory"}
    text = encode([background, evidence])
    keep = [key for key in cards if key in text]
    for key in keep:
        for parent in cards[key].get("dependencies", ()):
            if parent in cards and parent not in keep:
                keep.append(parent)
    if len(keep) == len(cards):
        return memory
    return {
        **background,
        "theory": {
            **theory,
            "claims": {k: cards[k] for k in keep},
            "omitted_uncited_cards": len(cards) - len(keep),
            "full_theory_digest": digest(theory),
        },
    }
