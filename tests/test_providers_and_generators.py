import io
import json
from unittest.mock import patch

from fulcrum.agents.providers import OpenAICompatibleProvider
from fulcrum.cli import main
from fulcrum.scaffolder import CodeScaffolder


def test_openai_compatible_provider_mocked():
    fake_body = json.dumps({
        "choices": [{"message": {"content": "hello from model"}}],
        "usage": {"prompt_tokens": 5, "completion_tokens": 3},
    }).encode("utf-8")

    class FakeResp(io.BytesIO):
        def __enter__(self):
            return self
        def __exit__(self, *args):
            pass

    with patch("urllib.request.urlopen", return_value=FakeResp(fake_body)):
        p = OpenAICompatibleProvider(base_url="http://localhost:11434/v1", model="qwen2.5-coder")
        resp = p.complete("hi")
        assert resp.ok is True
        assert resp.content == "hello from model"
        assert resp.usage["prompt_tokens"] == 5


def test_fastapi_and_threejs_generators(tmp_path):
    fa = CodeScaffolder.fastapi_project(tmp_path / "fa", "myapi")
    assert (fa / "app" / "main.py").exists()
    assert (fa / "tests" / "test_app.py").exists()

    tj = CodeScaffolder.threejs_game_project(tmp_path / "tj", "mygame")
    assert (tj / "index.html").exists()
    assert (tj / "main.js").exists()

    assert main(["generate", "fastapi", str(tmp_path / "cli_fa")]) == 0
