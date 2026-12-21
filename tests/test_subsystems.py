from pathlib import Path

from fulcrum.context_indexer import compress_symbols, index_directory
from fulcrum.mcp_server import FulcrumMcpServer
from fulcrum.registry import FulcrumRegistry
from fulcrum.skills_loader import load_skills_directory, parse_skill_markdown
from fulcrum.verifier import VerificationPipeline


def test_parse_skill_markdown():
    md = "---\nname: demo\ndescription: Demo skill\ncategory: test\ntags: a, b\n---\nBody"
    spec = parse_skill_markdown(md)
    assert spec.name == "demo"
    assert spec.description == "Demo skill"
    assert spec.category == "test"
    assert spec.tags == ("a", "b")


def test_load_skills_directory():
    reg = FulcrumRegistry()
    skills_dir = Path(__file__).resolve().parents[1] / "skills"
    loaded = load_skills_directory(skills_dir, reg)
    assert len(loaded) >= 3
    names = {s.name for s in reg.list_skills()}
    assert {"code-audit", "context-compress", "security-hardening"}.issubset(names)


def test_context_indexer_and_compress():
    src_dir = Path(__file__).resolve().parents[1] / "src"
    symbols = index_directory(src_dir)
    assert any(s.name == "FulcrumRegistry" for s in symbols)
    compact = compress_symbols(symbols)
    assert "FulcrumRegistry" in compact


def test_verifier_syntax_check():
    root = Path(__file__).resolve().parents[1]
    res = VerificationPipeline(root).check_python_syntax()
    assert res.passed is True


def test_mcp_server_initialize_and_tools():
    reg = FulcrumRegistry()
    root = Path(__file__).resolve().parents[1] / "src"
    srv = FulcrumMcpServer(reg, workspace=root)

    init_resp = srv.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init_resp["result"]["serverInfo"]["name"] == "fulcrum"

    list_resp = srv.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert any(t["name"] == "index_workspace" for t in list_resp["result"]["tools"])

    call_resp = srv.handle_request(
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "index_workspace", "arguments": {}}}
    )
    assert "FulcrumRegistry" in call_resp["result"]["content"][0]["text"]
