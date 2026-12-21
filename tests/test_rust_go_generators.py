from fulcrum.cli import main
from fulcrum.scaffolder import CodeScaffolder


def test_rust_and_go_generators(tmp_path):
    rs = CodeScaffolder.rust_cli_project(tmp_path / "rs_app", "demo_cli")
    assert (rs / "Cargo.toml").exists()
    assert (rs / "src" / "lib.rs").exists()
    assert (rs / "src" / "main.rs").exists()

    go = CodeScaffolder.go_service_project(tmp_path / "go_app", "demo_svc")
    assert (go / "go.mod").exists()
    assert (go / "main.go").exists()
    assert (go / "main_test.go").exists()

    assert main(["generate", "rust", str(tmp_path / "cli_rs")]) == 0
    assert main(["generate", "go", str(tmp_path / "cli_go")]) == 0
