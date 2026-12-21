from fulcrum.gamedev.mesh_tools import Mesh, Vec3, create_box, create_plane
from fulcrum.intelligence.token_optimizer import compact_diff, estimate_tokens, skeletonize_python
from fulcrum.scaffolder import CodeScaffolder


def test_skeletonize_and_diff():
    src = (
        "import os\n\n"
        "class Engine:\n"
        '    """Core engine."""\n'
        "    def run(self, x: int) -> int:\n"
        "        y = x + 1\n"
        "        return y * 2\n"
    )
    skel = skeletonize_python(src)
    assert "class Engine:" in skel
    assert "def run(self, x: int) -> int:" in skel
    assert "y = x + 1" not in skel
    assert estimate_tokens(skel) <= estimate_tokens(src)

    diff = compact_diff("a\nb\n", "a\nc\n", "demo.py")
    assert "-b" in diff and "+c" in diff


def test_code_scaffolder(tmp_path):
    mod, test = CodeScaffolder.python_module_and_test(tmp_path / "src", tmp_path / "tests", "alpha", "AlphaService")
    assert mod.exists() and test.exists()
    assert "class AlphaService:" in mod.read_text(encoding="utf-8")


def test_3d_mesh_box_plane_and_validation():
    box = create_box(2.0, 4.0, 6.0)
    assert box.validate() == []
    mn, mx = box.compute_aabb()
    assert mn == Vec3(-1.0, -2.0, -3.0)
    assert mx == Vec3(1.0, 2.0, 3.0)
    obj = box.export_obj()
    assert "o box" in obj and "f 1 2 3" in obj

    plane = create_plane(10.0, 10.0)
    assert plane.validate() == []

    bad = Mesh("bad", vertices=[Vec3(0, 0, 0)], triangles=[(0, 0, 5)])
    assert len(bad.validate()) == 1
