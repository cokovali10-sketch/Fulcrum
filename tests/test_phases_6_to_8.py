from fulcrum.agents.runtime import AgentProfile, AgentRuntime
from fulcrum.mcp_server import FulcrumMcpServer
from fulcrum.registry import FulcrumRegistry, SkillSpec
from fulcrum.workflows.engine import WorkflowEngine, WorkflowStep


def test_agent_runtime_assign_and_execute():
    rt = AgentRuntime()
    rt.register_agent(
        AgentProfile(
            role="auditor",
            description="Audits code",
            capabilities=("audit",),
            handler=lambda task: f"audited:{task.payload.get('target')}",
        )
    )
    task = rt.assign_task("auditor", {"target": "app.py"})
    done = rt.execute_task(task.task_id)
    assert done.status == "completed"
    assert done.result == "audited:app.py"


def test_workflow_engine_with_retry():
    attempts = {"n": 0}

    def flaky(ctx):
        attempts["n"] += 1
        if attempts["n"] < 2:
            raise RuntimeError("transient")
        return "ok"

    wf = WorkflowEngine()
    wf.register_workflow("audit", [WorkflowStep("step1", flaky, retries=1)])
    res = wf.run("audit")
    assert res.status == "completed"
    assert res.outputs["step1"] == "ok"


def test_mcp_hub_expanded_tools(tmp_path):
    (tmp_path / "service.py").write_text("def process_order():\n    pass\n", encoding="utf-8")
    reg = FulcrumRegistry()
    reg.register_skill(SkillSpec(name="order-audit", description="Audit order service", category="eng", tags=("order",)))
    srv = FulcrumMcpServer(reg, workspace=tmp_path)

    sym_resp = srv.handle_request({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "search_symbols", "arguments": {"query": "process_order"}},
    })
    assert "process_order" in sym_resp["result"]["content"][0]["text"]

    ctx_resp = srv.handle_request({
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "build_context", "arguments": {"task": "order", "token_budget": 500}},
    })
    assert "order-audit" in ctx_resp["result"]["content"][0]["text"]
