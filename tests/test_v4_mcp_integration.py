import json

from fulcrum.mcp_server import FulcrumMcpServer
from fulcrum.registry import FulcrumRegistry


def test_v4_mcp_skeletonize_patch_and_mesh(tmp_path):
    (tmp_path / "demo.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    srv = FulcrumMcpServer(FulcrumRegistry(), workspace=tmp_path)

    skel = srv.handle_request({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "fulcrum_skeletonize", "arguments": {"rel_path": "demo.py"}},
    })
    assert "def add(a, b):" in skel["result"]["content"][0]["text"]
    assert "return a + b" not in skel["result"]["content"][0]["text"]

    patch = srv.handle_request({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "fulcrum_preview_patch", "arguments": {"rel_path": "demo.py", "new_content": "def add(a, b):\n    return a * b\n"}},
    })
    assert "+    return a * b" in patch["result"]["content"][0]["text"]

    mesh = srv.handle_request({
        "jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {"name": "fulcrum_mesh_create", "arguments": {"kind": "sphere", "name": "orb"}},
    })
    data = json.loads(mesh["result"]["content"][0]["text"])
    assert data["asset"]["version"] == "2.0"
    assert data["nodes"][0]["name"] == "orb"
