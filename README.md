# Fulcrum

**Fulcrum** («Рычаг») — платформа-усилитель для ИИ-агентов: единый реестр скиллов, маршрутизатор MCP-инструментов, сжатие контекста и пайплайны верификации.

## Архитектура

- `src/fulcrum/registry.py` — центральный реестр скиллов и инструментов (`FulcrumRegistry`, `SkillSpec`, `ToolSpec`).
- `src/fulcrum/cli.py` — CLI (`fulcrum list`, `fulcrum search`).
- `skills/` — каталог модульных скиллов для агентов.
- `tests/` — автотесты (`pytest`).

## Быстрый старт

```bash
python -m pytest
python -m fulcrum.cli list
```
