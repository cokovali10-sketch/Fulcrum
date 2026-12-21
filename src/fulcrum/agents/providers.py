"""Provider-independent LLM interface (no paid API required for core Fulcrum)."""

from __future__ import annotations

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
