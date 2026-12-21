"""Provider-independent LLM interface (OpenAI-compatible / Ollama + UnavailableProvider)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass(frozen=True)
class ProviderResponse:
    ok: bool
    content: str
    model: str = ""
    usage: dict[str, int] = field(default_factory=dict)
    error: str | None = None


class LLMProvider(Protocol):
    name: str

    def complete(self, prompt: str, tools: list[dict[str, Any]] | None = None) -> ProviderResponse:
        ...


class UnavailableProvider:
    """Explicit fallback when no external LLM provider is configured."""

    name = "none"

    def complete(self, prompt: str, tools: list[dict[str, Any]] | None = None) -> ProviderResponse:
        return ProviderResponse(
            ok=False,
            content="",
            model="none",
            error="No LLM provider configured; deterministic Fulcrum subsystems remain available.",
        )


class OpenAICompatibleProvider:
    """Stdlib HTTP client for OpenAI-compatible APIs (OpenAI, Ollama, vLLM, LM Studio)."""

    name = "openai-compatible"

    def __init__(
        self,
        base_url: str = "http://localhost:11434/v1",
        api_key: str = "",
        model: str = "qwen2.5-coder",
        timeout: int = 30,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    def complete(self, prompt: str, tools: list[dict[str, Any]] | None = None) -> ProviderResponse:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
        }
        if tools:
            payload["tools"] = tools

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            content = data["choices"][0]["message"].get("content") or ""
            usage = data.get("usage") or {}
            return ProviderResponse(ok=True, content=content, model=self.model, usage=usage)
        except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError) as exc:
            return ProviderResponse(ok=False, content="", model=self.model, error=str(exc))
