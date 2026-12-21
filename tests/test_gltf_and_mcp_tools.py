import json

from fulcrum.gamedev.mesh_tools import create_box


def test_export_gltf_json():
    box = create_box(1.0, 1.0, 1.0, name="crate")
    data = json.loads(box.export_gltf_json())
    assert data["asset"]["version"] == "2.0"
    assert data["nodes"][0]["name"] == "crate"
    assert data["accessors"][0]["count"] == 8
    assert data["accessors"][1]["count"] == 36
