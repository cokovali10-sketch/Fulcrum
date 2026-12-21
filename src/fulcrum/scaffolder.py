"""Fast deterministic code scaffolding for AI agents."""

from __future__ import annotations

from pathlib import Path


class CodeScaffolder:
    """Generates clean, tested boilerplate modules without LLM token waste."""

    @staticmethod
    def python_module_and_test(
        src_dir: Path,
        tests_dir: Path,
        module_name: str,
        class_name: str,
    ) -> tuple[Path, Path]:
        src_dir.mkdir(parents=True, exist_ok=True)
        tests_dir.mkdir(parents=True, exist_ok=True)

        mod_path = src_dir / f"{module_name}.py"
        test_path = tests_dir / f"test_{module_name}.py"

        mod_path.write_text(
            f'"""{class_name} module."""\n\n'
            f"from __future__ import annotations\n\n\n"
            f"class {class_name}:\n"
            f"    def run(self) -> str:\n"
            f'        return "{module_name}:ok"\n',
            encoding="utf-8",
        )
        test_path.write_text(
            f"from {module_name} import {class_name}\n\n\n"
            f"def test_{module_name}_run():\n"
            f"    assert {class_name}().run() == \"{module_name}:ok\"\n",
            encoding="utf-8",
        )
        return mod_path, test_path
