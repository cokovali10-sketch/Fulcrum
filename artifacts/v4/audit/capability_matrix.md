# Fulcrum V4 Capability Matrix

| Feature | Implementation | Tests | Integration | Status |
|---|---|---|---|---|
| `FulcrumKernel` | `core/kernel.py` | `test_kernel_and_providers.py` | Unified runtime | Active |
| `FulcrumRegistry` & `SkillLoader` | `registry.py`, `skills_loader.py` | `test_registry.py`, `test_subsystems.py` | Kernel & CLI | Active |
| `SkillDependencyGraph` & `SkillRecommender` | `skills/dependencies.py`, `skills/engine.py` | `test_phases_2_to_5.py`, `test_security_graph_obs.py` | ContextEngine & MCP | Active |
| `IncrementalIndexer` & `CodeGraph` | `intelligence/incremental.py`, `code_graph.py` | `test_phases_2_to_5.py`, `test_security_graph_obs.py` | Kernel & MCP | Active |
| `ContextEngine` & `TokenOptimizer` | `intelligence/context_engine.py`, `token_optimizer.py` | `test_token_scaffold_gamedev.py` | Kernel & MCP | Active |
| `SqliteMemory` (FTS5) | `memory_sqlite.py` | `test_phases_2_to_5.py` | Kernel | Active |
| `SecurityEngine` (`PathGuard`, `SecretRedactor`, `AuditLogger`) | `security/path_guard.py`, `security/engine.py` | `test_foundation.py`, `test_security_graph_obs.py` | Kernel | Active |
| `AgentRuntime` & `WorkflowEngine` | `agents/runtime.py`, `workflows/engine.py` | `test_phases_6_to_8.py` | Kernel | Active |
| `MeshTools` (OBJ, glTF 2.0) | `gamedev/mesh_tools.py` | `test_token_scaffold_gamedev.py`, `test_gltf_and_mcp_tools.py` | Standalone | Expanding in V4 |
| `ECS Toolkit` | Planned in V4 Phase 10 | - | - | Pending |
| `PatchEngine` | Planned in V4 Phase 4 | - | - | Pending |
