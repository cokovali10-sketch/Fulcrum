# Fulcrum

**Fulcrum** («Рычаг») — инфраструктурная платформа для ИИ-агентов: реестр и граф зависимостей скиллов, мультиязычный инкрементальный индексатор кода, движок контекста с бюджетированием токенов, долговременная память на SQLite FTS5, безопасный `PatchEngine`, генератор проектов (FastAPI, Three.js), 3D/GameDev-инструментарий, провайдер OpenAI/Ollama и MCP-сервер на 20 инструментов.

## Основные подсистемы

- **Core & Security** (`src/fulcrum/core/`, `src/fulcrum/security/`): `FulcrumKernel`, `FulcrumConfig`, иерархия `FulcrumError`, `PathGuard`, `PermissionManager`, `SecretRedactor`, `AuditLogger`.
- **Skill Engine** (`src/fulcrum/registry.py`, `src/fulcrum/skills_loader.py`, `src/fulcrum/skills/`): загрузка `SKILL.md`, валидация, `SkillDependencyGraph`, `SkillRecommender`, **13 встроенных скиллов** (включая `fulcrum-intelligence`).
- **Token & Code Intelligence** (`src/fulcrum/context_indexer.py`, `src/fulcrum/intelligence/`): инкрементальный SHA-256 индексатор (Python AST, Rust, Go, TS/JS), `CodeGraph`, `ContextEngine`, `TaskRouter`, `skeletonize_python()` (−75% токенов), `fulcrum index` (−91% токенов).
- **Code Generation & Safe Patching** (`src/fulcrum/scaffolder.py`, `src/fulcrum/patch_engine.py`): `CodeScaffolder` (`fastapi_project`, `threejs_game_project`, `python_module_and_test`), `PatchEngine` (`preview`, `apply`, `rollback`).
- **3D & GameDev** (`src/fulcrum/gamedev/`): `mesh_tools` (`create_box`, `create_plane`, `create_uv_sphere`, `validate`, `compute_aabb`, OBJ и glTF 2.0 JSON экспорт), `ecs.World`.
- **Agents, Workflows, Memory & Plugins** (`src/fulcrum/agents/`, `src/fulcrum/workflows/`, `src/fulcrum/memory_sqlite.py`, `src/fulcrum/plugins.py`): `AgentRuntime`, `OpenAICompatibleProvider` (OpenAI / Ollama / vLLM), `UnavailableProvider`, `WorkflowEngine`, `SqliteMemory` (FTS5), `PluginManager`.
- **MCP Hub** (`src/fulcrum/mcp_server.py`): stdio JSON-RPC 2.0 сервер с **20 инструментами**.

## Быстрый старт

```bash
pip install --no-build-isolation .
fulcrum status
fulcrum doctor
fulcrum list
fulcrum index .
fulcrum generate fastapi ./my_api
fulcrum generate threejs ./my_game
fulcrum verify .
fulcrum mcp
```

## Тестирование и бенчмарки

```bash
python -m pytest -q        # 43 passed
python scripts/benchmark.py
```

Конфиги для подключения к ИИ-агентам находятся в `integrations/` (`claude_code`, `opencode`, `codex`, `gemini_cli`).
