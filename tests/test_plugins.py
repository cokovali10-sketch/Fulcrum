import pytest

from fulcrum.core.exceptions import FulcrumError
from fulcrum.plugins import PluginManager, PluginManifest
from fulcrum.registry import FulcrumRegistry, ToolSpec


class DemoPlugin:
    manifest = PluginManifest(name="demo-plugin", version="0.1.0", description="Demo")

    def register(self, registry: FulcrumRegistry) -> None:
        registry.register_tool(ToolSpec(name="ping", description="Ping", handler=lambda: "pong"))


def test_plugin_manager_register_and_duplicate():
    reg = FulcrumRegistry()
    pm = PluginManager(reg)
    pm.register_plugin(DemoPlugin())
    assert len(pm.list_plugins()) == 1
    assert reg.invoke_tool("ping") == "pong"

    with pytest.raises(FulcrumError):
        pm.register_plugin(DemoPlugin())
