import json
from dataclasses import dataclass

from fulcrum.core.configuration import FulcrumConfig
from fulcrum.core.kernel import FulcrumKernel
from fulcrum.gamedev.ecs import World
from fulcrum.gamedev.mesh_tools import create_box, create_plane, create_uv_sphere
from fulcrum.intelligence.router import TaskRouter
from fulcrum.patch_engine import PatchEngine
from fulcrum.scaffolder import CodeScaffolder
from fulcrum.verifier import VerificationPipeline


def test_scenario_a_nextjs_auth_modification(tmp_path):
    (tmp_path / "auth.ts").write_text("export function getSession() { return null; }\n", encoding="utf-8")
    decision = TaskRouter.route("Добавь авторизацию в существующий Next.js проект")
    assert decision.task_type == "security-implementation"
    assert "typescript" in decision.languages

    kernel = FulcrumKernel(FulcrumConfig(workspace=tmp_path))
    ctx = kernel.context_engine.build_context("auth getSession", token_budget=500)
    assert any("getSession" in s for s in ctx.symbols)

    pe = PatchEngine(tmp_path)
    diff = pe.preview("auth.ts", "export function getSession(token: string) { return Boolean(token); }\n")
    assert "+export function getSession(token: string)" in diff
    pe.apply("auth.ts", "export function getSession(token: string) { return Boolean(token); }\n")
    kernel.shutdown()


def test_scenario_b_new_python_backend(tmp_path):
    mod, test = CodeScaffolder.python_module_and_test(tmp_path / "src", tmp_path / "tests", "api_app", "ApiService")
    assert mod.exists() and test.exists()
    res = VerificationPipeline(tmp_path).check_python_syntax()
    assert res.passed is True


def test_scenario_c_3d_building_asset():
    building = create_box(width=10.0, height=20.0, depth=10.0, name="tower")
    assert building.validate() == []
    assert "o tower" in building.export_obj()
    gltf = json.loads(building.export_gltf_json())
    assert gltf["asset"]["version"] == "2.0"


def test_scenario_d_game_prototype():
    @dataclass
    class Transform:
        x: float
        y: float
        z: float

    ground = create_plane(50.0, 50.0, name="ground")
    player_mesh = create_uv_sphere(1.0, name="player")
    assert ground.validate() == [] and player_mesh.validate() == []

    world = World()
    player = world.create_entity()
    world.add_component(player, Transform(0.0, 1.0, 0.0))
    assert len(list(world.query(Transform))) == 1
