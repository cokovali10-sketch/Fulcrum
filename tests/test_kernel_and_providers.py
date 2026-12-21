from fulcrum.agents.providers import UnavailableProvider
from fulcrum.core.configuration import FulcrumConfig
from fulcrum.core.kernel import FulcrumKernel


def test_fulcrum_kernel_lifecycle(tmp_path):
    kernel = FulcrumKernel(FulcrumConfig(workspace=tmp_path))
    st = kernel.status()
    assert st["started"] is True
    assert st["tools"] >= 7
    kernel.shutdown()
    assert kernel.status()["started"] is False


def test_unavailable_provider_never_fabricates():
    p = UnavailableProvider()
    resp = p.complete("hello")
    assert resp.ok is False
    assert resp.content == ""
    assert "No LLM provider configured" in (resp.error or "")
