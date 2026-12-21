# Fulcrum Architecture Audit (v0.1.0)

## Current Modules
- `src/fulcrum/registry.py`: `SkillSpec`, `ToolSpec`, `FulcrumRegistry` (in-memory dict store).
- `src/fulcrum/skills_loader.py`: `parse_skill_markdown`, `load_skills_directory` (basic YAML-like frontmatter).
- `src/fulcrum/context_indexer.py`: `SymbolInfo`, `index_python_file`, `index_regex_file`, `index_directory`, `compress_symbols` (Python AST + Rust/Go/TS regex).
- `src/fulcrum/verifier.py`: `CheckResult`, `VerificationPipeline` (`py_compile` + `pytest`).
- `src/fulcrum/memory.py`: `MemoryEntry`, `AgentMemory` (append-only JSONL).
- `src/fulcrum/mcp_server.py`: `FulcrumMcpServer` (stdio JSON-RPC 2.0: `initialize`, `tools/list`, `tools/call`).
- `src/fulcrum/cli.py`: `list`, `search`, `index`, `verify`, `mcp`.

## Architectural Gaps
1. No centralized configuration (`FulcrumConfig`) or typed exception hierarchy (`FulcrumError`).
2. No workspace path confinement (`PathGuard`) in MCP or Verifier.
3. Flat module layout (`src/fulcrum/*.py`) needs gradual modularization into `core/`, `security/`, `intelligence/`, `memory/`, `verification/`, `mcp/` while preserving backward-compatible imports.
4. No incremental indexing or SQLite FTS5 memory yet.
