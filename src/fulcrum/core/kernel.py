"""Unified Fulcrum Kernel with lifecycle management and dependency injection."""

from __future__ import annotations

from pathlib import Path

from fulcrum.agents.runtime import AgentRuntime
from fulcrum.core.configuration import FulcrumConfig
from fulcrum.intelligence.code_graph import CodeGraph
from fulcrum.intelligence.context_engine import ContextEngine
from fulcrum.intelligence.incremental import IncrementalIndexer
from fulcrum.mcp_server import FulcrumMcpServer
from fulcrum.memory_sqlite import SqliteMemory
from fulcrum.observability.metrics import MetricsCollector
from fulcrum.plugins import PluginManager
from fulcrum.registry import FulcrumRegistry
from fulcrum.security.engine import AuditLogger, PermissionManager
from fulcrum.security.path_guard import PathGuard
from fulcrum.skills.engine import SkillRecommender
from fulcrum.skills_loader import load_skills_directory
from fulcrum.workflows.engine import WorkflowEngine


class FulcrumKernel:
    """Single cohesive runtime wiring all Fulcrum subsystems."""

    def __init__(self, config: FulcrumConfig | None = None) -> None:
        self.config = config or FulcrumConfig.from_env()
        self.config.validate()
        ws = self.config.resolved_workspace()

        self.path_guard = PathGuard(ws)
        self.permissions = PermissionManager({"read"})
        self.audit = AuditLogger(ws / ".fulcrum" / "audit.jsonl")
        self.metrics = MetricsCollector()

        self.registry = FulcrumRegistry()
        self._load_skills(ws)
        self.recommender = SkillRecommender(self.registry)

        self.indexer = IncrementalIndexer(ws)
        self.code_graph = CodeGraph(ws)
        self.context_engine = ContextEngine(self.registry, self.indexer)

        self.memory = SqliteMemory(ws / ".fulcrum" / "memory.db")
        self.plugins = PluginManager(self.registry)
        self.agents = AgentRuntime()
        self.workflows = WorkflowEngine()
        self.mcp = FulcrumMcpServer(self.registry, workspace=ws)
        self._started = True

    def _load_skills(self, workspace: Path) -> None:
        if self.config.skills_dir and self.config.skills_dir.exists():
            load_skills_directory(self.config.skills_dir, self.registry)
            return
        bundled = Path(__file__).resolve().parents[1] / "bundled_skills"
        repo_skills = Path(__file__).resolve().parents[3] / "skills"
        target = bundled if bundled.exists() else repo_skills
        if target.exists():
            load_skills_directory(target, self.registry)

    def status(self) -> dict[str, object]:
        return {
            "started": self._started,
            "workspace": str(self.config.resolved_workspace()),
            "skills": len(self.registry.list_skills()),
            "tools": len(self.registry.list_tools()),
            "agents": len(self.agents.list_agents()),
            "workflows": len(self.workflows.list_workflows()),
            "plugins": len(self.plugins.list_plugins()),
        }

    def shutdown(self) -> None:
        if self._started:
            self.memory.close()
            self._started = False
