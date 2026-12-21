from dataclasses import dataclass

from fulcrum.gamedev.ecs import World
from fulcrum.gamedev.mesh_tools import create_uv_sphere
from fulcrum.patch_engine import PatchEngine


@dataclass
class Pos:
    x: float
    y: float


@dataclass
class Vel:
    dx: float
    dy: float


def test_patch_engine_preview_apply_and_rollback(tmp_path):
    pe = PatchEngine(tmp_path)
    pe.apply("app.py", "x = 1\n")
    diff = pe.preview("app.py", "x = 2\n")
    assert "-x = 1" in diff and "+x = 2" in diff

    pe.apply("app.py", "x = 2\n")
    assert (tmp_path / "app.py").read_text(encoding="utf-8") == "x = 2\n"

    assert pe.rollback("app.py") is True
    assert (tmp_path / "app.py").read_text(encoding="utf-8") == "x = 1\n"


def test_ecs_world_lifecycle_and_query():
    w = World()
    e1 = w.create_entity()
    e2 = w.create_entity()
    w.add_component(e1, Pos(1.0, 2.0))
    w.add_component(e1, Vel(0.5, 0.0))
    w.add_component(e2, Pos(3.0, 4.0))

    results = list(w.query(Pos, Vel))
    assert len(results) == 1
    assert results[0][0] == e1
    w.destroy_entity(e1)
    assert list(w.query(Pos, Vel)) == []


def test_uv_sphere_valid():
    sphere = create_uv_sphere(radius=2.0, segments=12, rings=6)
    assert sphere.validate() == []
    assert len(sphere.triangles) > 0
