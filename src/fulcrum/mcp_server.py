"""JSON-RPC 2.0 MCP server exposing Fulcrum registry, indexer, context, verifier, and memory."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from fulcrum import __version__
from fulcrum.context_indexer import compress_symbols, index_directory
from fulcrum.intelligence.context_engine import ContextEngine
from fulcrum.intelligence.incremental import IncrementalIndexer
from fulcrum.memory import AgentMemory
from fulcrum.registry import FulcrumRegistry, ToolSpec
from fulcrum.skills.engine import SkillRecommender
from fulcrum.verifier import VerificationPipeline


class FulcrumMcpServer:
    """Stdio JSON-RPC 2.0 MCP server."""

    def __init__(self, registry: FulcrumRegistry, workspace: Path | None = None) -> None:
        self.registry = registry
        self.workspace = (workspace or Path.cwd()).resolve()
        self.memory = AgentMemory(self.workspace / ".fulcrum" / "memory.jsonl")
        self.indexer = IncrementalIndexer(self.workspace)
        self.context_engine = ContextEngine(self.registry, self.indexer)
        self.recommender = SkillRecommender(self.registry)
        self._register_builtin_tools()

    def _register_builtin_tools(self) -> None:
        existing = {t.name for t in self.registry.list_tools()}
        tools = [
            ToolSpec(
                name="index_workspace",
                description="Index Python, Rust, Go, and TS/JS symbols in the workspace.",
                handler=lambda: compress_symbols(index_directory(self.workspace)),
                tags=("context", "index"),
            ),
            ToolSpec(
                name="search_symbols",
                description="Search indexed symbols by name.",
                handler=lambda query: (self.indexer.update(), compress_symbols(self.indexer.find_symbol(query)))[1],
                tags=("intelligence", "symbols"),
            ),
            ToolSpec(
                name="build_context",
                description="Assemble token-budgeted, explainable context for a task.",
                handler=lambda task, token_budget=1000: json.dumps(
                    self.context_engine.build_context(task, token_budget=int(token_budget)).__dict__
                ),
                tags=("context",),
            ),
            ToolSpec(
                name="recommend_skills",
                description="Recommend relevant skills for a task.",
                handler=lambda task, limit=3: "\n".join(
                    f"{r.skill.name} (score={r.score}): {r.skill.description}"
                    for r in self.recommender.recommend(task, limit=int(limit))
                ),
                tags=("skills",),
            ),
            ToolSpec(
                name="verify_workspace",
                description="Run syntax and test verification on the workspace.",
                handler=lambda include_pytest=False: "\n".join(
                    f"[{'PASS' if r.passed else 'FAIL'}] {r.name}: {r.details}"
                    for r in VerificationPipeline(self.workspace).run_all(include_pytest=include_pytest)
                ),
                tags=("verify", "qa"),
            ),
            ToolSpec(
                name="remember_note",
                description="Store a persistent note in Fulcrum agent memory.",
                handler=lambda key, value, tags="": str(
                    self.memory.remember(key, value, tuple(t.strip() for t in tags.split(",") if t.strip()))
                ),
                tags=("memory",),
            ),
            ToolSpec(
                name="recall_notes",
                description="Search persistent notes in Fulcrum agent memory.",
                handler=lambda query: "\n".join(f"{e.key}: {e.value}" for e in self.memory.recall(query)),
                tags=("memory",),
            ),
        ]
        for t in tools:
            if t.name not in existing:
                self.registry.register_tool(t)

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
            try:
                req = json.loads(line)
                if not isinstance(req, dict):
                    raise ValueError("Request must be a JSON object")
                resp = self.handle_request(req)
            except Exception as exc:
                resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
