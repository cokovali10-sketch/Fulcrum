"""Verification pipeline for post-edit quality gates."""

from __future__ import annotations

import py_compile
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    details: str


class VerificationPipeline:
    """Runs deterministic quality checks on a target repository."""

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()

    def check_python_syntax(self) -> CheckResult:
        errors: list[str] = []
        count = 0
        for py_file in sorted(self.root.rglob("*.py")):
            if any(part in {"__pycache__", ".venv", "venv", ".git"} for part in py_file.parts):
                continue
            count += 1
            try:
                py_compile.compile(str(py_file), doraise=True)
            except py_compile.PyCompileError as exc:
                errors.append(f"{py_file.name}: {exc.msg}")
        if errors:
            return CheckResult("python-syntax", False, "; ".join(errors))
        return CheckResult("python-syntax", True, f"Compiled {count} Python files cleanly")

    def run_pytest(self) -> CheckResult:
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"],
            cwd=str(self.root),
            capture_output=True,
            text=True,
            timeout=120,
        )
        output = (proc.stdout + "\n" + proc.stderr).strip()
        return CheckResult("pytest", proc.returncode == 0, output)

    def run_all(self, include_pytest: bool = True) -> list[CheckResult]:
        results = [self.check_python_syntax()]
        if include_pytest:
            results.append(self.run_pytest())
        return results
