from fulcrum.intelligence.quality_scanner import find_unused_imports


def test_find_unused_imports(tmp_path):
    f = tmp_path / "sample.py"
    f.write_text(
        "from __future__ import annotations\n"
        "import json\n"
        "import os\n"
        "from pathlib import Path\n\n"
        "def run(p: Path):\n"
        "    return json.dumps({'ok': True})\n",
        encoding="utf-8",
    )
    unused = find_unused_imports(f)
    assert unused == ["os"]
