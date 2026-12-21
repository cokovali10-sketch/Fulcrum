"""JSON-RPC 2.0 MCP server exposing Fulcrum registry, indexer, verifier, and memory."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from fulcrum import __version__
from fulcrum.context_indexer import compress_symbols, index_directory
from fulcrum.memory import AgentMemory
from fulcrum.registry import FulcrumRegistry, ToolSpec
from fulcrum.verifier import VerificationPipeline


class FulcrumMcpServer:
    """Minimal stdio JSON-RPC 2.0 MCP server."""

    def __init__(self, registry: FulcrumRegistry, workspace: Path | None = None) -> None:
        self.registry = registry
        self.workspace = (workspace or Path.cwd()).resolve()
        self.memory = AgentMemory(self.workspace / ".fulcrum" / "memory.jsonl")
        self._register_builtin_tools()

    def _register_builtin_tools(self) -> None:
        existing = {t.name for t in self.registry.list_tools()}
        if "index_workspace" not in existing:
            self.registry.register_tool(
                ToolSpec(
                    name="index_workspace",
                    description="Index Python, Rust, Go, and TS/JS symbols in the workspace.",
                    handler=lambda: compress_symbols(index_directory(self.workspace)),
                    tags=("context", "index"),
                )
            )
        if "verify_workspace" not in existing:
            self.registry.register_tool(
                ToolSpec(
                    name="verify_workspace",
                    description="Run syntax and test verification on the workspace.",
                    handler=lambda include_pytest=False: "\n".join(
                        f"[{'PASS' if r.passed else 'FAIL'}] {r.name}: {r.details}"
                        for r in VerificationPipeline(self.workspace).run_all(include_pytest=include_pytest)
                    ),
                    tags=("verify", "qa"),
                )
            )
        if "remember_note" not in existing:
            self.registry.register_tool(
                ToolSpec(
                    name="remember_note",
                    description="Store a persistent note in Fulcrum agent memory.",
                    handler=lambda key, value, tags="": str(
                        self.memory.remember(key, value, tuple(t.strip() for t in tags.split(",") if t.strip()))
                    ),
                    tags=("memory",),
                )
            )
        if "recall_notes" not in existing:
            self.registry.register_tool(
                ToolSpec(
                    name="recall_notes",
                    description="Search persistent notes in Fulcrum agent memory.",
                    handler=lambda query: "\n".join(f"{e.key}: {e.value}" for e in self.memory.recall(query)),
                    tags=("memory",),
                )
            )

    def handle_request(self, req: dict[str, Any]) -> dict[str, Any]:
        req_id = req.get("id")
        method = req.get("method")
        params = req.get("params") or {}

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "serverInfo": {"name": "fulcrum", "version": __version__},
                    "capabilities": {"tools": {}},
                },
            }

        if method == "tools/list":
            tools = [
                {
                    "name": t.name,
                    "description": t.description,
                    "inputSchema": {"type": "object", "properties": {}},
                }
                for t in self.registry.list_tools()
            ]
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}

        if method == "tools/call":
            name = params.get("name", "")
            arguments = params.get("arguments") or {}
            try:
                output = self.registry.invoke_tool(name, **arguments)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"content": [{"type": "text", "text": str(output)}]},
                }
            except Exception as exc:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32000, "message": str(exc)},
                }

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }

    def serve_stdio(self) -> None:
        for raw_line in sys.stdin:
            line = raw_line.strip()
            if not line:
                continue
            req = json.loads(line)
            resp = self.handle_request(req)
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
