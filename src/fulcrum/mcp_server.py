"""JSON-RPC 2.0 MCP server exposing Fulcrum registry, indexer, context, verifier, and memory."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from fulcrum import __version__
from fulcrum.context_indexer import compress_symbols, index_directory
from fulcrum.gamedev.mesh_tools import create_box, create_plane, create_uv_sphere
from fulcrum.intelligence.code_graph import CodeGraph
from fulcrum.intelligence.context_engine import ContextEngine
from fulcrum.intelligence.incremental import IncrementalIndexer
from fulcrum.intelligence.router import TaskRouter
from fulcrum.intelligence.token_optimizer import skeletonize_python
from fulcrum.memory import AgentMemory
from fulcrum.patch_engine import PatchEngine
from fulcrum.registry import FulcrumRegistry, ToolSpec
from fulcrum.scaffolder import CodeScaffolder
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
        self.patch_engine = PatchEngine(self.workspace)
        self.code_graph = CodeGraph(self.workspace)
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
            ToolSpec(
                name="fulcrum_skeletonize",
                description="Skeletonize a Python file in the workspace to save tokens.",
                handler=lambda rel_path: skeletonize_python(
                    self.patch_engine.guard.resolve_safe(rel_path).read_text(encoding="utf-8")
                ),
                tags=("tokens", "intelligence"),
            ),
            ToolSpec(
                name="fulcrum_preview_patch",
                description="Preview a unified diff patch for a workspace file.",
                handler=lambda rel_path, new_content: self.patch_engine.preview(rel_path, new_content),
                tags=("patch", "code"),
            ),
            ToolSpec(
                name="fulcrum_mesh_create",
                description="Create and validate a 3D mesh (box, plane, sphere) and export glTF 2.0 JSON.",
                handler=lambda kind="box", name="mesh": (
                    create_uv_sphere(name=name) if kind == "sphere"
                    else create_plane(name=name) if kind == "plane"
                    else create_box(name=name)
                ).export_gltf_json(),
                tags=("3d", "gamedev"),
            ),
            ToolSpec(
                name="fulcrum_apply_patch",
                description="Atomically apply a file change within the workspace with backup.",
                handler=lambda rel_path, new_content: str(self.patch_engine.apply(rel_path, new_content)),
                tags=("patch", "code"),
            ),
            ToolSpec(
                name="fulcrum_rollback_patch",
                description="Rollback a file to its previous backup.",
                handler=lambda rel_path: str(self.patch_engine.rollback(rel_path)),
                tags=("patch", "code"),
            ),
            ToolSpec(
                name="fulcrum_analyze_impact",
                description="Find references and affected files for a symbol.",
                handler=lambda symbol_name: json.dumps(self.code_graph.analyze_impact(symbol_name)),
                tags=("intelligence", "graph"),
            ),
            ToolSpec(
                name="fulcrum_get_imports",
                description="Extract Python imports from a workspace file.",
                handler=lambda rel_path: json.dumps(
                    self.code_graph.get_imports(self.patch_engine.guard.resolve_safe(rel_path))
                ),
                tags=("intelligence", "graph"),
            ),
            ToolSpec(
                name="fulcrum_route_task",
                description="Deterministically route a task to languages, subsystems, and skills.",
                handler=lambda task: json.dumps(TaskRouter.route(task).__dict__),
                tags=("router", "planning"),
            ),
            ToolSpec(
                name="fulcrum_list_skills",
                description="List all registered skills in Fulcrum.",
                handler=lambda: "\n".join(f"{s.name} ({s.category}): {s.description}" for s in self.registry.list_skills()),
                tags=("skills",),
            ),
            ToolSpec(
                name="fulcrum_generate_fastapi",
                description="Generate a FastAPI project inside the workspace.",
                handler=lambda rel_dir, project_name="app": str(
                    CodeScaffolder.fastapi_project(self.patch_engine.guard.resolve_safe(rel_dir), project_name)
                ),
                tags=("scaffold", "python"),
            ),
            ToolSpec(
                name="fulcrum_generate_threejs",
                description="Generate a Three.js 3D game starter inside the workspace.",
                handler=lambda rel_dir, project_name="threejs-game": str(
                    CodeScaffolder.threejs_game_project(self.patch_engine.guard.resolve_safe(rel_dir), project_name)
                ),
                tags=("scaffold", "3d", "gamedev"),
            ),
            ToolSpec(
                name="fulcrum_mesh_validate",
                description="Validate a procedural 3D mesh (box, plane, sphere).",
                handler=lambda kind="box", name="mesh": json.dumps(
                    (
                        create_uv_sphere(name=name) if kind == "sphere"
                        else create_plane(name=name) if kind == "plane"
                        else create_box(name=name)
                    ).validate()
                ),
                tags=("3d", "qa"),
            ),
            ToolSpec(
                name="fulcrum_system_status",
                description="Return Fulcrum MCP server version, workspace, and tool/skill counts.",
                handler=lambda: json.dumps({
                    "version": __version__,
                    "workspace": str(self.workspace),
                    "skills": len(self.registry.list_skills()),
                    "tools": len(self.registry.list_tools()),
                }),
                tags=("diagnostics",),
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
