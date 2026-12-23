from app.agents.execution import run_execution_node
from app.orchestration.graph import build_pre_approval_graph, build_execution_graph, route_after_monitoring


def test_pre_approval_graph_nodes_present():
    g = build_pre_approval_graph()
    nodes = set(g.nodes.keys())
    for expected in ["orchestrator", "research", "data_analysis", "planning", "communication", "monitoring"]:
        assert expected in nodes
    assert "execution" not in nodes  # Enforces HITL gate persistently


def test_execution_graph_blocks_unapproved():
    result = run_execution_node({"approval_granted": False, "communication_output": {"email_body": "Secret"}})
    assert result["final_execution_result"]["status"] == "blocked_pending_approval"


def test_monitoring_retry_routing_and_end():
    assert route_after_monitoring({"monitoring_report": {"should_retry": False}}) == "__end__"
    assert route_after_monitoring({"monitoring_report": {"should_retry": True, "retry_target_agent": "communication"}}) == "communication"
    assert build_execution_graph() is not None
