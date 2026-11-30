"""OpenAI adapter (Responses API) behind the common `ModelClient` interface.

Standard library only. Requests are stateless (`store: false`): the conversation is resent each
turn and the model's own output items, reasoning included, are passed back as they came.
"""

from __future__ import annotations

import http.client
import json
import os
import ssl
import time
import urllib.error
import urllib.request
from typing import Callable, Sequence

from .client import Message, ModelError, Reply, ToolCall, ToolSpec, Usage
from .prices import LONG_CONTEXT_TOKENS, cost_usd, price_of

URL = "https://api.openai.com/v1/responses"
RETRY_STATUS = {408, 409, 429, 500, 502, 503, 504}

# (url, headers, body, timeout) -> (status, response text)
Transport = Callable[[str, dict, bytes, float], tuple[int, str]]


def _https_transport(ca_bundle: str | None) -> Transport:
    context = ssl.create_default_context(cafile=ca_bundle or None)
    if ca_bundle:
        # Python 3.13+ also demands strict RFC 5280 form from every certificate in the chain, which
        # the root certificates of some HTTPS-inspecting proxies do not have. The chain and the host
        # name are still verified.
        context.verify_flags &= ~ssl.VERIFY_X509_STRICT

    def send(url: str, headers: dict, body: bytes, timeout: float) -> tuple[int, str]:
        request = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=timeout, context=context) as response:
                return response.status, response.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read().decode("utf-8", "replace")

    return send


def estimate_tokens(text: str) -> int:
    """A deliberately high estimate: real tokenisers give fewer tokens than characters / 3."""
    return len(text) // 3 + 1


class OpenAIClient:
    def __init__(self, model: str, api_key: str, *, effort: str | None = None, transport: Transport | None = None,
                 ca_bundle: str | None = None, timeout: float = 300, retries: int = 3, cache_key: str | None = None):
        price_of(model)  # refuse a model we cannot cost
        self.model = model
        self.effort = effort
        self.cache_key = cache_key
        self.timeout = timeout
        self.retries = retries
        self._key = api_key
        self._send = transport or _https_transport(ca_bundle)

    @classmethod
    def from_env(cls, model: str, **options) -> "OpenAIClient":
        key = os.environ.get("OPENAI_API_KEY")
        if not key:
            raise ModelError("OPENAI_API_KEY is not set; put it in the project's .env file")
        options.setdefault("ca_bundle", os.environ.get("TASK_FACTORY_CA_BUNDLE") or os.environ.get("SSL_CERT_FILE"))
        return cls(model, key, **options)

    # -- request -----------------------------------------------------------------------------

    @staticmethod
    def _items(messages: list[Message]) -> list[dict]:
        items: list[dict] = []
        for m in messages:
            role = m["role"]
            if role == "tool":
                items.append({"type": "function_call_output", "call_id": m["tool_call_id"], "output": m["content"]})
            elif role == "assistant":
                if m.get("raw"):
                    items.extend(m["raw"])
                    continue
                if m.get("content"):
                    items.append({"role": "assistant", "content": m["content"]})
                for call in m.get("tool_calls", []):
                    items.append({"type": "function_call", "call_id": call.id, "name": call.name,
                                  "arguments": json.dumps(call.arguments)})
            else:
                items.append({"role": "user", "content": m["content"]})
        return items

    def _body(self, system: str, messages: list[Message], tools: Sequence[ToolSpec], max_tokens: int) -> dict:
        body: dict = {"model": self.model, "instructions": system, "input": self._items(messages),
                      "max_output_tokens": max_tokens, "store": False, "include": ["reasoning.encrypted_content"]}
        if tools:
            body["tools"] = [{"type": "function", "name": t.name, "description": t.description,
                              "parameters": t.parameters, "strict": False} for t in tools]
        if self.effort:
            body["reasoning"] = {"effort": self.effort}
        if self.cache_key:
            body["prompt_cache_key"] = self.cache_key
        return body

    def worst_case_cost(self, system: str, messages: list[Message], tools: Sequence[ToolSpec] = (),
                        max_tokens: int = 4096) -> float:
        tokens = estimate_tokens(json.dumps(self._body(system, messages, tools, max_tokens)))
        return cost_usd(self.model, tokens, max_tokens)

    # -- call --------------------------------------------------------------------------------

    def chat(self, system: str, messages: list[Message], tools: Sequence[ToolSpec] = (),
             max_tokens: int = 4096) -> Reply:
        body = self._body(system, messages, tools, max_tokens)
        data = json.dumps(body).encode()
        if estimate_tokens(data.decode()) > LONG_CONTEXT_TOKENS:
            raise ModelError("the request is too long: it would be billed at the long-context rate")
        headers = {"Authorization": f"Bearer {self._key}", "Content-Type": "application/json"}
        last = ""
        for attempt in range(self.retries):
            if attempt:
                time.sleep(2 ** attempt)
            try:
                status, text = self._send(URL, headers, data, self.timeout)
            except (OSError, TimeoutError, http.client.HTTPException) as exc:  # it may or may not have been billed
                raise ModelError(f"no answer from the model service: {exc}", transient=True) from exc
            if status == 200:
                try:
                    return self._reply(json.loads(text))
                except (ValueError, KeyError, TypeError, AttributeError) as exc:  # a reply of an unexpected shape
                    raise ModelError(f"unreadable reply from the model service: {type(exc).__name__}: {exc}; "
                                     f"{text[:300]}") from exc
            last = f"HTTP {status}: {text[:500]}"
            if status not in RETRY_STATUS:
                break
        raise ModelError(last)

    def _reply(self, data: dict) -> Reply:
        if data.get("error"):
            raise ModelError(str(data["error"]))
        texts, calls = [], []
        output = data.get("output") or []
        for item in output:
            if item.get("type") == "message":
                texts += [part.get("text", "") for part in item.get("content", []) if part.get("type") == "output_text"]
            elif item.get("type") == "function_call":
                try:
                    arguments = json.loads(item.get("arguments") or "{}")
                    if not isinstance(arguments, dict):
                        raise ValueError
                except ValueError:
                    arguments = {"_unreadable_arguments": str(item.get("arguments"))[:200]}
                calls.append(ToolCall(item["call_id"], item["name"], arguments))
        u = data.get("usage") or {}
        cached = int((u.get("input_tokens_details") or {}).get("cached_tokens", 0))
        used_in, used_out = int(u.get("input_tokens", 0)), int(u.get("output_tokens", 0))
        usage = Usage(used_in, used_out, cost_usd(self.model, used_in, used_out, cached), cached)
        text = "\n".join(t for t in texts if t)
        if data.get("status") == "incomplete" and not calls:
            reason = (data.get("incomplete_details") or {}).get("reason", "unknown")
            text = (text + f"\n[reply cut off: {reason}]").strip()
        return Reply(text, tuple(calls), usage, output)
