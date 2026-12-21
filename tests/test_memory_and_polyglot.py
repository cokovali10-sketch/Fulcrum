from fulcrum.context_indexer import index_directory
from fulcrum.mcp_server import FulcrumMcpServer
from fulcrum.memory import AgentMemory
from fulcrum.registry import FulcrumRegistry


def test_polyglot_indexer(tmp_path):
    (tmp_path / "main.rs").write_text("pub fn compile_ir() {}\nstruct Node {}\n", encoding="utf-8")
    (tmp_path / "srv.go").write_text("func StartGateway() {}\ntype Config struct {}\n", encoding="utf-8")
    (tmp_path / "app.ts").write_text("export function renderApp() {}\nclass Store {}\n", encoding="utf-8")

    symbols = index_directory(tmp_path)
    names = {s.name for s in symbols}
    assert {"compile_ir", "Node", "StartGateway", "Config", "renderApp", "Store"}.issubset(names)


def test_agent_memory_roundtrip(tmp_path):
    mem = AgentMemory(tmp_path / "mem.jsonl")
    mem.remember("arch", "NEX uses zero-dep Rust", tags=("nex", "rust"))
    hits = mem.recall("zero-dep")
    assert len(hits) == 1
    assert hits[0].key == "arch"


def test_mcp_memory_and_verify_tools(tmp_path):
    (tmp_path / "ok.py").write_text("def hello():\n    return 1\n", encoding="utf-8")
    srv = FulcrumMcpServer(FulcrumRegistry(), workspace=tmp_path)

    srv.handle_request({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": "remember_note", "arguments": {"key": "k1", "value": "v1"}},
    })
    recall = srv.handle_request({
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {"name": "recall_notes", "arguments": {"query": "k1"}},
    })
    assert "k1: v1" in recall["result"]["content"][0]["text"]

    verify = srv.handle_request({
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {"name": "verify_workspace", "arguments": {"include_pytest": False}},
    })
    assert "[PASS] python-syntax" in verify["result"]["content"][0]["text"]
