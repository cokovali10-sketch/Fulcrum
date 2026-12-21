# Technical Debt (v0.1.0)

1. `FulcrumMcpServer.serve_stdio()` does not handle malformed JSON or non-dict JSON-RPC requests.
2. `AgentMemory` uses linear scan over JSONL; needs SQLite FTS5 for scale.
3. `context_indexer.py` re-indexes all files on every call; needs file-hash incremental caching.
4. `cli.py` lacks `--json` output mode and `doctor` / `status` commands.
