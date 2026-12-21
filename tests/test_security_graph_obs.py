import pytest

from fulcrum.cli import main
from fulcrum.core.exceptions import SecurityPolicyError, SkillValidationError
from fulcrum.intelligence.code_graph import CodeGraph
from fulcrum.observability.metrics import MetricsCollector
from fulcrum.security.engine import AuditLogger, PermissionManager, SecretRedactor
from fulcrum.skills.dependencies import SkillDependencyGraph


def test_skill_dependency_graph_and_cycle():
    g = SkillDependencyGraph()
    g.add_skill("base", ())
    g.add_skill("audit", ("base",))
    assert g.resolve("audit") == ["base", "audit"]

    g.add_skill("a", ("b",))
    g.add_skill("b", ("a",))
    with pytest.raises(SkillValidationError):
        g.resolve("a")


def test_code_graph_imports_and_impact(tmp_path):
    (tmp_path / "a.py").write_text("import json\ndef target_fn():\n    pass\n", encoding="utf-8")
    (tmp_path / "b.py").write_text("from a import target_fn\ntarget_fn()\n", encoding="utf-8")

    cg = CodeGraph(tmp_path)
    assert "json" in cg.get_imports(tmp_path / "a.py")
    impact = cg.analyze_impact("target_fn")
    assert impact["reference_count"] >= 2
    assert "b.py" in impact["affected_files"]


def test_security_engine_redaction_permissions_audit(tmp_path):
    redacted = SecretRedactor.redact("token=ghp_1234567890abcdef123456")
    assert "1234567890abcdef" not in redacted
    assert "ghp_***3456" in redacted

    pm = PermissionManager({"read"})
    pm.require("read")
    with pytest.raises(SecurityPolicyError):
        pm.require("write")

    audit = AuditLogger(tmp_path / "audit.jsonl")
    audit.log("scan", "agent", "ok", "key=sk-1234567890abcdef123456")
    content = (tmp_path / "audit.jsonl").read_text(encoding="utf-8")
    assert "1234567890abcdef" not in content


def test_metrics_and_cli_doctor_status(capsys):
    mc = MetricsCollector()
    mc.record("index_workspace", 12.5)
    snap = mc.snapshot()
    assert snap["index_workspace"]["calls"] == 1

    assert main(["doctor"]) == 0
    assert "skills_loaded" in capsys.readouterr().out
    assert main(["status"]) == 0
    assert "Fulcrum v" in capsys.readouterr().out
