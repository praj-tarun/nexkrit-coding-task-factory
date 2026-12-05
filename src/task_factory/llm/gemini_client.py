"""Google Gemini adapter (generateContent API) behind the common `ModelClient` interface.

Standard library only, like the OpenAI adapter. It exists so the reviewer panel can run on a model family other
than the one that generates the tasks (decision 4: the model that writes the reference must not be its only
judge). Tool calls are supported, since roles return structured results through a tool.
"""

from __future__ import annotations

import http.client
import json
import os
import time
import uuid
from typing import Sequence

from .client import Message, ModelError, Reply, ToolCall, ToolSpec, Usage
from .openai_client import RETRY_STATUS, Transport, _https_transport, estimate_tokens
from .prices import LONG_CONTEXT_TOKENS, cost_usd, price_of

URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


class GeminiClient:
    def __init__(self, model: str, api_key: str, *, transport: Transport | None = None, ca_bundle: str | None = None,
                 timeout: float = 300, retries: int = 3, **_ignored):
        price_of(model)  # refuse a model we cannot cost
        self.model = model
        self.timeout = timeout
        self.retries = retries
        self._key = api_key
        self._send = transport or _https_transport(ca_bundle)

    @classmethod
    def from_env(cls, model: str, **options) -> "GeminiClient":
        key = os.environ.get("GEMINI_API_KEY")
        if not key:
            raise ModelError("GEMINI_API_KEY is not set; put it in the project's .env file")
        options.setdefault("ca_bundle", os.environ.get("TASK_FACTORY_CA_BUNDLE") or os.environ.get("SSL_CERT_FILE"))
        return cls(model, key, **options)

    # -- request -----------------------------------------------------------------------------

    @staticmethod
    def _contents(messages: list[Message]) -> list[dict]:
        names: dict[str, str] = {}  # tool call id -> function name, for the function responses
        contents: list[dict] = []
        for m in messages:
            role = m["role"]
            if role == "tool":
                contents.append({"role": "user", "parts": [{"functionResponse": {
                    "name": names.get(m["tool_call_id"], "tool"), "response": {"content": m["content"]}}}]})
            elif role == "assistant":
                if m.get("raw"):
                    contents.append(m["raw"])
                    continue
                parts = [{"text": m["content"]}] if m.get("content") else []
                for call in m.get("tool_calls", []):
                    names[call.id] = call.name
                    parts.append({"functionCall": {"name": call.name, "args": call.arguments}})
                contents.append({"role": "model", "parts": parts or [{"text": ""}]})
            else:
                contents.append({"role": "user", "parts": [{"text": m["content"]}]})
        for m in messages:  # names of calls replayed through "raw"
            for call in m.get("tool_calls", []):
                names.setdefault(call.id, call.name)
        return contents

    def _body(self, system: str, messages: list[Message], tools: Sequence[ToolSpec], max_tokens: int) -> dict:
        body: dict = {"systemInstruction": {"parts": [{"text": system}]}, "contents": self._contents(messages),
                      "generationConfig": {"maxOutputTokens": max_tokens}}
        if tools:
            body["tools"] = [{"functionDeclarations": [
                {"name": t.name, "description": t.description, "parametersJsonSchema": t.parameters} for t in tools]}]
        return body

    def worst_case_cost(self, system: str, messages: list[Message], tools: Sequence[ToolSpec] = (),
                        max_tokens: int = 4096) -> float:
        tokens = estimate_tokens(json.dumps(self._body(system, messages, tools, max_tokens)))
        return cost_usd(self.model, tokens, max_tokens)

    # -- call --------------------------------------------------------------------------------

    def chat(self, system: str, messages: list[Message], tools: Sequence[ToolSpec] = (),
             max_tokens: int = 4096) -> Reply:
        data = json.dumps(self._body(system, messages, tools, max_tokens)).encode()
        if estimate_tokens(data.decode()) > LONG_CONTEXT_TOKENS:
            raise ModelError("the request is too long for this adapter's cost estimate")
        headers = {"x-goog-api-key": self._key, "Content-Type": "application/json"}
        url = URL.format(model=self.model)
        last = ""
        for attempt in range(self.retries):
            if attempt:
                time.sleep(2 ** attempt)
            try:
                status, text = self._send(url, headers, data, self.timeout)
            except (OSError, TimeoutError, http.client.HTTPException) as exc:
                raise ModelError(f"no answer from the model service: {exc}", transient=True) from exc
            if status == 200:
                try:
                    return self._reply(json.loads(text))
                except (ValueError, KeyError, TypeError, AttributeError) as exc:
                    raise ModelError(f"unreadable reply from the model service: {type(exc).__name__}: {exc}; "
                                     f"{text[:300]}") from exc
            last = f"HTTP {status}: {text[:500]}"
            if status not in RETRY_STATUS:
                break
        raise ModelError(last)

    def _reply(self, data: dict) -> Reply:
        if data.get("error"):
            raise ModelError(str(data["error"]))
        u = data.get("usageMetadata") or {}
        cached = int(u.get("cachedContentTokenCount", 0))
        used_in = int(u.get("promptTokenCount", 0))
        used_out = int(u.get("candidatesTokenCount", 0)) + int(u.get("thoughtsTokenCount", 0))  # thinking is billed as output
        usage = Usage(used_in, used_out, cost_usd(self.model, used_in, used_out, cached), cached)
        candidates = data.get("candidates") or []
        if not candidates:
            reason = (data.get("promptFeedback") or {}).get("blockReason", "no candidate")
            return Reply(f"[no reply: {reason}]", (), usage, None)
        content = candidates[0].get("content") or {"role": "model", "parts": []}
        texts, calls = [], []
        for part in content.get("parts") or []:
            if part.get("thought"):
                continue
            if "text" in part:
                texts.append(part["text"])
            elif "functionCall" in part:
                fc = part["functionCall"]
                args = fc.get("args") if isinstance(fc.get("args"), dict) else {}
                calls.append(ToolCall(fc.get("id") or f"call-{uuid.uuid4().hex[:8]}", fc.get("name", ""), args))
        text = "\n".join(t for t in texts if t)
        if candidates[0].get("finishReason") not in (None, "STOP") and not calls:
            text = (text + f"\n[reply cut off: {candidates[0].get('finishReason')}]").strip()
        return Reply(text, tuple(calls), usage, content)
