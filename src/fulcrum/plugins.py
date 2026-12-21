"""Public Plugin & SDK system for extending Fulcrum."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from fulcrum.core.exceptions import FulcrumError
from fulcrum.registry import FulcrumRegistry


@dataclass(frozen=True)
class PluginManifest:
    name: str
    version: str
    description: str
    permissions: tuple[str, ...] = ("read",)


class FulcrumPlugin(Protocol):
    manifest: PluginManifest

    def register(self, registry: FulcrumRegistry) -> None:
        ...


class PluginManager:
    """Manages plugin registration and manifest validation."""

    def __init__(self, registry: FulcrumRegistry) -> None:
        self.registry = registry
        self._plugins: dict[str, PluginManifest] = {}

    def register_plugin(self, plugin: FulcrumPlugin) -> None:
        m = plugin.manifest
        if not m.name.strip():
            raise FulcrumError("Plugin name cannot be empty")
        if m.name in self._plugins:
            raise FulcrumError(f"Plugin '{m.name}' is already registered")
        plugin.register(self.registry)
        self._plugins[m.name] = m

    def list_plugins(self) -> list[PluginManifest]:
        return list(self._plugins.values())
