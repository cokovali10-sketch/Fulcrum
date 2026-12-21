"""Security Engine: permissions, secret redaction, and audit logging."""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from fulcrum.core.exceptions import SecurityPolicyError

_SECRET_PATTERNS = [
    re.compile(r"(gh[pousr]_[A-Za-z0-9_]{12,})"),
    re.compile(r"(sk-[A-Za-z0-9]{16,})"),
    re.compile(r"(AIza[0-9A-Za-z_-]{20,})"),
]


class SecretRedactor:
    """Redacts known secret token patterns from text."""

    @staticmethod
    def redact(text: str) -> str:
        result = text
        for pat in _SECRET_PATTERNS:
            result = pat.sub(lambda m: m.group(1)[:4] + "***" + m.group(1)[-4:], result)
        return result


class PermissionManager:
    """Separates read, write, and execute permissions."""

    def __init__(self, allowed_scopes: set[str] | None = None) -> None:
        self.allowed_scopes = allowed_scopes if allowed_scopes is not None else {"read"}

    def require(self, scope: str) -> None:
        if scope not in self.allowed_scopes:
            raise SecurityPolicyError(f"Permission denied: '{scope}' scope is not enabled")


class AuditLogger:
    """Append-only JSONL security audit log with automatic secret redaction."""

    def __init__(self, log_path: Path) -> None:
        self.log_path = log_path
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, action: str, actor: str, status: str, details: str = "") -> None:
        entry = {
            "timestamp": time.time(),
            "action": action,
            "actor": actor,
            "status": status,
            "details": SecretRedactor.redact(details),
        }
        with self.log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
