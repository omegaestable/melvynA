"""Direct, stateless inference. Never accept an origin from a prompt or manifest."""

import re
from typing import Literal

import httpx
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from . import USER_AGENT
from .credentials import ProblemError, load_key, redact

OM = "https://os.openmathmodel.org/v1"
OA = "https://api.openai.com/v1"
PROFESSOR = "gpt-6.3-astra"
REFEREE = "glm"
LEGACY_MUSE = "meta/muse-spark-open"
ROSTER = {
    "kimi": "moonshotai/kimi-k3.1-pro",
    "deepseek": "deepseek/deepseek-v4.1-flash",
    "inkling": "thinkingmachines/inkling-2-small",
    "glm": "z-ai/glm-5.3",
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


def error_class(response):
    try:
        code = str(response.json().get("error", {}).get("code", "")).lower()
    except (ValueError, AttributeError):
        code = ""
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


class Client:
    def __init__(self, *, transport=None, key_loader=load_key, timeout=360):
        self.key_loader = key_loader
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

    async def generate(self, payload, *, professor=False, postdoc=False):
        url = OA + "/responses" if professor else OM + "/chat/completions"
        allowed = (
            (PROFESSOR,)
            if professor
            else (ROSTER["kimi"],)
            if postdoc
            else tuple(ROSTER[k] for k in (*ACTIVE, REFEREE))
        )
        if (postdoc and professor) or payload["model"] not in allowed:
            raise ProblemError("Incompatible provider binding")
        try:
            headers = self.headers(professor)
        except ProblemError:
            return Receipt(status="failed", error="credential")
        try:
            # A large reasoning allowance can take longer than a worker turn.
            options = {"timeout": None} if professor else {}
            r = await self.http.post(url, headers=headers, json=payload, **options)
            if r.status_code != 200:
                return Receipt(
                    status="failed" if r.status_code < 500 else "unknown",
                    error=error_class(r),
                    request_id=redact(
                        r.headers.get("x-request-id", r.headers.get("request-id", ""))
                    )[:200],
                    retry_after=redact(r.headers.get("retry-after", ""))[:60],
                    http_status=r.status_code,
                )
            if "text/event-stream" in r.headers.get("content-type", ""):
                return Receipt(status="unknown", error="unexpected_stream")
            receipt = unpack(r.json(), professor)
            if receipt.text and receipt.actual != payload["model"]:
                return receipt.model_copy(
                    update={"status": "unknown", "error": "unverified_model", "text": ""}
                )
            return receipt
        except (TimeoutError, httpx.HTTPError):
            return Receipt(status="unknown", error="transport")
        except (ValueError, KeyError, IndexError, TypeError, AttributeError, ValidationError):
            return Receipt(status="unknown", error="invalid_envelope")
