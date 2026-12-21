# Fulcrum

**Fulcrum** («Рычаг») — инфраструктурная платформа для ИИ-агентов: реестр и граф зависимостей скиллов, мультиязычный инкрементальный индексатор кода, движок контекста с бюджетированием токенов, долговременная память на SQLite FTS5, мультиагентный рантайм, движок воркфлоу, система безопасности и MCP-сервер.

## Основные подсистемы

- **Core & Security** (`src/fulcrum/core/`, `src/fulcrum/security/`): `FulcrumConfig`, иерархия `FulcrumError`, `PathGuard`, `PermissionManager`, `SecretRedactor`, `AuditLogger`.
- **Skill Engine** (`src/fulcrum/registry.py`, `src/fulcrum/skills_loader.py`, `src/fulcrum/skills/`): загрузка `SKILL.md`, валидация, `SkillDependencyGraph` (обнаружение циклов) и `SkillRecommender`, 10 встроенных скиллов.
- **Code Intelligence & Context Engine** (`src/fulcrum/context_indexer.py`, `src/fulcrum/intelligence/`): инкрементальный SHA-256 индексатор (Python AST, Rust, Go, TS/JS), `CodeGraph` (`get_imports`, `find_references`, `analyze_impact`) и `ContextEngine` с оценкой токенов.
- **Persistent Memory** (`src/fulcrum/memory.py`, `src/fulcrum/memory_sqlite.py`): JSONL и SQLite FTS5 память с пространствами имён и важностью.
- **Agents, Workflows & Plugins** (`src/fulcrum/agents/`, `src/fulcrum/workflows/`, `src/fulcrum/plugins.py`): `AgentRuntime`, `WorkflowEngine` (с `retries`), `PluginManager`.
- **MCP Hub** (`src/fulcrum/mcp_server.py`): stdio JSON-RPC 2.0 сервер (`index_workspace`, `search_symbols`, `build_context`, `recommend_skills`, `verify_workspace`, `remember_note`, `recall_notes`).
- **Observability & Verification** (`src/fulcrum/observability/`, `src/fulcrum/verifier.py`): `MetricsCollector`, `VerificationPipeline`.

## Быстрый старт

```bash
pip install --no-build-isolation .
fulcrum status
fulcrum doctor
fulcrum list
fulcrum index .
fulcrum verify .
fulcrum mcp
```

## Тестирование и бенчмарки

```bash
python -m pytest -q        # 26 passed
python scripts/benchmark.py
```

Конфиги для подключения к ИИ-агентам находятся в `integrations/` (`claude_code`, `opencode`, `codex`, `gemini_cli`).
