"""Typed exception hierarchy for Fulcrum."""


class FulcrumError(Exception):
    """Base exception for all Fulcrum subsystems."""


class RegistryError(FulcrumError):
    """Raised on skill/tool registration or lookup errors."""


class SkillValidationError(FulcrumError):
    """Raised when a SKILL.md or skill metadata fails validation."""


class SecurityPolicyError(FulcrumError):
    """Raised when a security boundary (e.g. PathGuard) is violated."""


class VerificationError(FulcrumError):
    """Raised when verification pipeline execution fails."""


class MemoryError(FulcrumError):
    """Raised on agent memory storage or retrieval errors."""


class McpProtocolError(FulcrumError):
    """Raised on malformed or unsupported MCP JSON-RPC requests."""
