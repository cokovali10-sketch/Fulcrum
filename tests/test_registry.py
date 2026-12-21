import pytest

from fulcrum.cli import build_default_registry, main
from fulcrum.registry import FulcrumRegistry, SkillSpec, ToolSpec


def test_register_and_search_skill():
    reg = FulcrumRegistry()
    reg.register_skill(SkillSpec(name="sec-scan", description="Security scanner", category="security", tags=("sast",)))
    res = reg.search("sast")
    assert len(res["skills"]) == 1
    assert res["skills"][0].name == "sec-scan"


def test_register_and_invoke_tool():
    reg = FulcrumRegistry()
    reg.register_tool(ToolSpec(name="add", description="Add two numbers", handler=lambda a, b: a + b))
    assert reg.invoke_tool("add", a=2, b=3) == 5


def test_unknown_tool_raises():
    reg = FulcrumRegistry()
    with pytest.raises(KeyError):
        reg.invoke_tool("missing")


def test_cli_list_and_search(capsys):
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "code-audit" in out

    assert main(["search", "tokens"]) == 0
    out = capsys.readouterr().out
    assert "context-compress" in out
