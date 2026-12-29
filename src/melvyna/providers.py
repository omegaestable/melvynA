"""Direct, stateless inference. Never accept an origin from a prompt or manifest."""

import json
import re
from contextvars import ContextVar
from typing import Literal

import httpx
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from . import USER_AGENT
from .credentials import ProblemError, load_key, redact
from .storage import encode

OM = "https://os.openmathmodel.org/v1"
OA = "https://api.openai.com/v1"
PROFESSOR = "gpt-6.3-astra"
PROFESSOR_MAX = 128000
MAX_OUTPUT = 128000
SOL = "gpt-6.2-sol"
SOL_OUTPUT = 40000
REFEREE = "glm"
LEGACY_MUSE = "meta/muse-spark-open"
ROSTER = {
    "kimi": "moonshotai/kimi-k3.1-pro",
    "deepseek": "deepseek/deepseek-v4.1-flash",
    "inkling": "thinkingmachines/inkling-2-small",
    "glm": "z-ai/glm-5.4",
}
# Only these two families rotate through drafting and routine specialist roles.
ACTIVE = ("deepseek", "inkling")
COUNCIL = "council200"


class Model(BaseModel):
    id: str = Field(pattern=r"^[\w.-]+/[\w.-]+$")
    name: str
    owned_by: str
    context_window: int = Field(gt=0)
    input_modalities: list[str]
    supported_reasoning_efforts: list[str] = []
    default_reasoning_effort: str | None = None
    capabilities: dict = {}

    def options(self, effort=None, modality="text"):
        if modality not in self.input_modalities:
            raise ProblemError("Unsupported input modality")
        if effort is None:
            return {}
        if effort not in self.supported_reasoning_efforts:
            raise ProblemError("Unsupported reasoning setting")
        if effort in ("off", "on"):
            return {"reasoning": {"enabled": effort == "on"}}
        return {"reasoning_effort": effort}


class Receipt(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["ok", "incomplete", "refused", "failed", "unknown"]
    text: str = ""
    actual: str = ""
    request_id: str = ""
    usage: dict | None = None
    finish_reason: str = ""
    error: str = ""
    retry_after: str = ""
    http_status: int | None = None
    searches: list[dict] = Field(default_factory=list, exclude_if=lambda rows: not rows)
    service_tier: str = Field(default="", exclude_if=lambda value: not value)


def error_class(response):
    try:
        code = str(response.json().get("error", {}).get("code", "")).lower()
    except (ValueError, AttributeError):
        code = ""
    if code in {"context_length_exceeded", "context_window_exceeded", "input_too_long"} or (
        response.status_code in (400, 413, 422)
        and re.search(
            "context (?:window|length)|too many tokens", response.text[:1000], re.IGNORECASE
        )
    ):
        return "context_overflow"
    if "quota" in code or "credit" in code or response.status_code == 402:
        return "quota"
    if response.status_code == 503:
        detail = response.text[:1000].lower()
        if "quota" in detail or "credit" in detail:
            return "quota"
        if "no healthy upstream" in detail:
            return "unavailable_upstream"
        if re.fullmatch("[a-z_]{1,50}", code):
            return "unavailable_" + code
        return "service_busy" if "busy" in detail else "http_503"
    return {
        401: "authentication",
        403: "permission",
        429: "rate_limit",
        400: "bad_request",
        404: "not_found",
    }.get(response.status_code, f"http_{response.status_code}")


def unpack(data, professor=False):
    fields = {
        "request_id": redact(str(data.get("id", ""))),
        "actual": redact(str(data.get("model", ""))),
        "usage": data.get("usage"),
    }
    if professor:
        fields["service_tier"] = str(data.get("service_tier") or "")
        # Only public search provenance, never reasoning items or raw tool events.
        fields["searches"] = [
            {
                "status": row.get("status"),
                "action": {
                    key: value
                    for key, value in (row.get("action") or {}).items()
                    if key in ("type", "query", "queries", "url", "sources")
                },
            }
            for row in data.get("output", [])
            if row.get("type") == "web_search_call"
        ]
        parts = [
            p
            for item in data.get("output", [])
            if item.get("type") == "message"
            for p in item.get("content", [])
        ]
        refused = any(p["type"] == "refusal" for p in parts)
        answer = "\n".join(p["text"] for p in parts if p["type"] == "output_text")
        done = data.get("status") == "completed"
        fields["finish_reason"] = str(data.get("status", ""))[:60]
        reason = (data.get("incomplete_details") or {}).get("reason")
        if reason == "content_filter":
            refused = True
        elif not done and (
            data.get("status") != "incomplete" or reason not in (None, "max_output_tokens")
        ):
            return Receipt(status="unknown", error="response_failed", text=redact(answer), **fields)
    else:
        choice = data["choices"][0]
        message = choice["message"]
        refused = bool(message.get("refusal")) or choice["finish_reason"] == "content_filter"
        answer = message.get("content") or ""
        done = choice["finish_reason"] == "stop"
        fields["finish_reason"] = str(choice["finish_reason"])[:60]
    if refused:
        return Receipt(status="refused", error="refusal", **fields)
    if not isinstance(answer, str) or not answer.strip():
        return Receipt(status="incomplete", error="no_visible_answer", **fields)
    return Receipt(
        status="ok" if done else "incomplete",
        text=redact(answer),
        error="" if done else "truncated",
        **fields,
    )


def damaged_receipt(data, expected):
    """Recover only attributable visible output, never hidden reasoning or refused text."""
    invalid = Receipt(status="unknown", error="invalid_envelope")
    if not isinstance(data, dict) or data.get("model") != expected:
        return invalid
    visible = []
    if expected in (SOL, PROFESSOR):
        if (
            isinstance(data.get("incomplete_details"), dict)
            and data["incomplete_details"].get("reason") == "content_filter"
        ):
            return invalid
        output = data.get("output")
        for item in output if isinstance(output, list) else []:
            if not isinstance(item, dict) or item.get("type") != "message":
                continue
            parts = item.get("content")
            for part in parts if isinstance(parts, list) else []:
                if not isinstance(part, dict):
                    continue
                if part.get("type") == "refusal":
                    return invalid
                if part.get("type") == "output_text" and isinstance(part.get("text"), str):
                    visible.append(part["text"])
    else:
        choices = data.get("choices")
        choice = choices[0] if isinstance(choices, list) and choices else {}
        if isinstance(choice, dict) and choice.get("finish_reason") != "content_filter":
            msg = choice.get("message")
            if (
                isinstance(msg, dict)
                and not msg.get("refusal")
                and isinstance(msg.get("content"), str)
            ):
                visible.append(msg["content"])
    return Receipt(
        status="unknown",
        error="invalid_envelope",
        text=redact("\n".join(visible)),
        actual=expected,
        request_id=redact(str(data.get("id", "")))[:200],
        usage=data["usage"] if isinstance(data.get("usage"), dict) else None,
    )


# Task-local capture lets the scheduler preserve partial SSE text when a campaign
# deadline cancels an active stream. Never store reasoning or arbitrary event data.
visible_stream = ContextVar("visible_stream", default=None)


def interrupted(capture, error):
    return Receipt(
        status="unknown",
        error=error,
        text=redact("".join(capture.get("parts", []))),
        **capture.get("fields", {}),
    )


async def streamed_receipt(response, expected):
    """Only a matching terminal event can complete a Responses request."""
    parts = []
    fields = {"request_id": redact(response.headers.get("x-request-id", ""))[:200]}
    if (capture := visible_stream.get()) is not None:
        capture.update(parts=parts, fields=fields)
    error = "interrupted_stream"
    data = []
    try:
        async for line in response.aiter_lines():
            if line.startswith("data:"):
                data.append(line[5:].lstrip())
            if line or not data:
                continue
            raw = "\n".join(data)
            data.clear()
            if raw == "[DONE]":
                break
            event = json.loads(raw)
            kind = event["type"]
            item = event.get("response") or {}
            if item.get("id"):
                fields["request_id"] = redact(str(item["id"]))[:200]
            if isinstance(item.get("usage"), dict):
                fields["usage"] = item["usage"]
            if item.get("model"):
                fields["actual"] = redact(str(item["model"]))
                if fields["actual"] != expected:
                    parts.clear()
                    return Receipt(status="unknown", error="unverified_model", **fields)
            if kind == "response.output_text.delta":
                if not isinstance(event["delta"], str):
                    raise ValueError
                parts.append(event["delta"])
            elif kind in ("response.completed", "response.incomplete"):
                if item.get("model") != expected or kind != "response." + item["status"]:
                    raise ValueError
                result = unpack(item, True)
                if not result.text and parts and result.status == "incomplete":
                    result.text = redact("".join(parts))
                return result.model_copy(update=fields)
            elif kind in ("response.failed", "error"):
                if item.get("model") == expected and item.get("output"):
                    partial = unpack(item, True)
                    if partial.text:
                        parts = [partial.text]
                error = "response_failed"
                break
    except (TimeoutError, httpx.HTTPError):
        pass
    except (ValueError, KeyError, TypeError, AttributeError):
        error = "invalid_stream"
    return Receipt(status="unknown", error=error, text=redact("".join(parts)), **fields)


class Client:
    def __init__(
        self, *, transport=None, key_loader=load_key, timeout=360, wait_for_completion=False
    ):
        self.key_loader = key_loader
        self.wait_for_completion = wait_for_completion
        self.http = httpx.AsyncClient(
            transport=transport,
            trust_env=False,
            follow_redirects=False,
            timeout=httpx.Timeout(timeout, connect=15),
            headers={"User-Agent": USER_AGENT + " (Open Math OS client)"},
        )

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        await self.http.aclose()

    def headers(self, professor=False):
        key = self.key_loader("openai" if professor else "openmathos")
        return {"Authorization": "Bearer " + key}

    async def discover(self):
        models, seen, params = {}, set(), {}
        headers = self.headers()
        for _ in range(100):
            try:
                r = await self.http.get(OM + "/models", headers=headers, params=params, timeout=25)
                if r.status_code != 200:
                    raise ProblemError("Catalog refused: " + error_class(r))
                page = r.json()
                for row in page["data"]:
                    if row["id"].startswith("claude-openmathos-"):
                        continue
                    model = Model.model_validate(row)
                    if model.id in models:
                        raise ProblemError("Duplicate catalog ID")
                    models[model.id] = model
                if not page.get("has_more"):
                    if not models:
                        raise ProblemError("No original models available")
                    return models
                cursor = page["last_id"]
                if not cursor or cursor in seen:
                    raise ProblemError("Catalog cursor loop")
                seen.add(cursor)
                params = {"after_id": cursor}
            except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError):
                raise ProblemError("Catalog unreachable or unexpected schema") from None
        raise ProblemError("Catalog page limit reached")

    async def discover_sol(self):
        response = await self.http.get(OA + "/models", headers=self.headers(True), timeout=25)
        if response.status_code != 200 or SOL not in {m["id"] for m in response.json()["data"]}:
            raise ProblemError("Sol unavailable")

    async def discover_paid(self, models, *, timeout=25):
        """Verify pinned IDs. A missing window is unknown, never invented."""
        requested = set(models)
        if not requested or not requested <= {SOL, PROFESSOR}:
            raise ProblemError("Unapproved paid discovery")
        try:
            response = await self.http.get(
                OA + "/models", headers=self.headers(True), timeout=timeout
            )
            if response.status_code != 200:
                raise ProblemError("Paid catalog refused: " + error_class(response))
            found = {}
            for row in response.json()["data"]:
                mid = row["id"]
                if mid not in requested:
                    continue
                window = row.get("context_window")
                effort = "max" if mid == PROFESSOR else "xhigh"
                if (
                    mid in found
                    or (window is not None and (type(window) is not int or window <= 0))
                    or "text" not in row.get("input_modalities", ["text"])
                    or effort not in row.get("supported_reasoning_efforts", [effort])
                ):
                    raise ProblemError("Incompatible paid catalog entry: " + mid)
                found[mid] = window
            if set(found) != requested:
                raise ProblemError(
                    "Unavailable paid models: " + ", ".join(sorted(requested - found.keys()))
                )
            return found
        except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError):
            raise ProblemError("Paid catalog unreachable or unexpected schema") from None

    async def count_input(self, request):
        """Count a stateless Responses input without executing tools or generating output."""
        if request.get("model") not in (PROFESSOR, SOL):
            raise ProblemError("Unapproved token count model")
        keys = ("model", "input", "instructions", "reasoning", "text", "tools", "tool_choice")
        payload = {k: request[k] for k in keys if k in request}
        try:
            response = await self.http.post(
                OA + "/responses/input_tokens",
                headers={**self.headers(True), "Content-Type": "application/json"},
                content=encode(payload).encode(),
                timeout=None,
            )
            if response.status_code != 200:
                reason = error_class(response)
                if reason == "context_overflow":
                    return None
                raise ProblemError(f"Token count refused ({reason}). No generation sent.")
            data = response.json()
            n = data["input_tokens"]
            if data["object"] != "response.input_tokens" or type(n) is not int or n <= 0:
                raise ValueError
            return n
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            raise ProblemError("Token count unavailable or invalid. No generation sent.") from None

    async def generate(self, payload, *, professor=False, postdoc=False, sol=False):
        openai = professor or sol
        url = OA + "/responses" if openai else OM + "/chat/completions"
        allowed = (
            (SOL,)
            if sol
            else (PROFESSOR,)
            if professor
            else (ROSTER["kimi"],)
            if postdoc
            else tuple(ROSTER[k] for k in (*ACTIVE, REFEREE))
        )
        if sum((postdoc, professor, sol)) > 1 or payload["model"] not in allowed:
            raise ProblemError("Incompatible provider binding")
        try:
            headers = self.headers(openai)
        except ProblemError:
            return Receipt(status="failed", error="credential")
        data = None
        try:
            # A large reasoning allowance can take longer than a worker turn.
            options = {"timeout": None} if openai or self.wait_for_completion else {}
            headers["Content-Type"] = "application/json"
            async with self.http.stream(
                "POST", url, headers=headers, content=encode(payload).encode(), **options
            ) as r:
                if r.status_code == 200 and "text/event-stream" in r.headers.get(
                    "content-type", ""
                ):
                    if openai and payload.get("stream"):
                        return await streamed_receipt(r, payload["model"])
                    return Receipt(status="unknown", error="unexpected_stream")
                await r.aread()
            if r.status_code != 200:
                try:
                    usage = r.json().get("usage")
                except (ValueError, AttributeError):
                    usage = None
                return Receipt(
                    usage=usage if isinstance(usage, dict) else None,
                    status="failed" if r.status_code < 500 else "unknown",
                    error=error_class(r),
                    request_id=redact(
                        r.headers.get("x-request-id", r.headers.get("request-id", ""))
                    )[:200],
                    retry_after=redact(r.headers.get("retry-after", ""))[:60],
                    http_status=r.status_code,
                )
            data = r.json()
            receipt = unpack(data, openai)
            if (receipt.text or openai) and receipt.actual != payload["model"]:
                return receipt.model_copy(
                    update={"status": "unknown", "error": "unverified_model", "text": ""}
                )
            return receipt
        except (TimeoutError, httpx.HTTPError):
            return Receipt(status="unknown", error="transport")
        except (ValueError, KeyError, IndexError, TypeError, AttributeError, ValidationError):
            return damaged_receipt(data, payload["model"])
