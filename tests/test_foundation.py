import pytest

from fulcrum.core.configuration import FulcrumConfig
from fulcrum.core.exceptions import FulcrumError, SecurityPolicyError
from fulcrum.security.path_guard import PathGuard


def test_path_guard_allows_inside_and_blocks_escape(tmp_path):
    guard = PathGuard(tmp_path)
    inside = guard.resolve_safe("sub/file.py")
    assert inside.is_relative_to(tmp_path.resolve())
    assert guard.is_safe("sub/file.py") is True

    outside = tmp_path.parent / "outside.txt"
    assert guard.is_safe(outside) is False
    with pytest.raises(SecurityPolicyError):
        guard.resolve_safe(outside)


def test_fulcrum_config_validate(tmp_path):
    cfg = FulcrumConfig(workspace=tmp_path, max_file_size_mb=5)
    cfg.validate()
    assert cfg.resolved_memory_path() == tmp_path.resolve() / ".fulcrum" / "memory.jsonl"

    bad_cfg = FulcrumConfig(workspace=tmp_path, max_file_size_mb=0)
    with pytest.raises(FulcrumError):
        bad_cfg.validate()
