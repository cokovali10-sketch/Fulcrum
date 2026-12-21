# Security Audit (v0.1.0)

1. **Workspace Path Confinement**: `FulcrumMcpServer` and `VerificationPipeline` accept paths without a centralized `PathGuard` enforcing `is_relative_to(workspace_root)`.
2. **Untrusted Skill Content**: `skills_loader.py` parses `SKILL.md` as data only (safe, no code execution), but needs explicit trust/permission metadata.
3. **JSON-RPC Input Validation**: `FulcrumMcpServer.serve_stdio()` calls `json.loads(line)` without catching `json.JSONDecodeError` or non-dict payloads.
4. **No Hardcoded Secrets**: Verified zero hardcoded secrets in `src/` and `tests/`.
