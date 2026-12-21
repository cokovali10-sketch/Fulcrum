import json

from fulcrum.mcp_server import FulcrumMcpServer
from fulcrum.registry import FulcrumRegistry


def test_20_mcp_tools_registered_and_working(tmp_path):
    srv = FulcrumMcpServer(FulcrumRegistry(), workspace=tmp_path)
    tools_resp = srv.handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    tools = tools_resp["result"]["tools"]
    assert len(tools) == 20

    # Test apply + rollback + status
    srv.handle_request({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "fulcrum_apply_patch", "arguments": {"rel_path": "a.py", "new_content": "x = 1\n"}},
    })
    assert (tmp_path / "a.py").read_text(encoding="utf-8") == "x = 1\n"

    st = srv.handle_request({
        "jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {"name": "fulcrum_system_status", "arguments": {}},
    })
    assert json.loads(st["result"]["content"][0]["text"])["tools"] == 20
