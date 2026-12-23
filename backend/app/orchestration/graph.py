from langgraph.graph import END, START, StateGraph
from app.agents.state import FlowPilotState
from app.agents.orchestrator import run_orchestrator_node
from app.agents.research import run_research_node
from app.agents.data_analysis import run_data_analysis_node
from app.agents.planning import run_planning_node
from app.agents.communication import run_communication_node
from app.agents.monitoring import run_monitoring_node
from app.agents.execution import run_execution_node


def route_after_monitoring(state: FlowPilotState) -> str:
    mon = state.get("monitoring_report", {})
    if mon.get("should_retry"):
        target = mon.get("retry_target_agent")
        if target in {"research", "data_analysis", "planning", "communication"}:
            return target
    # Stop graph before Execution so HITL approval is enforced persistently in PostgreSQL.
    return END


def build_pre_approval_graph():
    """Compiles the 6-agent autonomous pipeline up to the Human-in-the-Loop approval gate.

    Execution sequence:
    START -> orchestrator -> research -> data_analysis -> planning -> communication -> monitoring
          -> (conditional retry back to failed agent) OR END (persisted as awaiting_approval)
    """
    graph = StateGraph(FlowPilotState)
    graph.add_node("orchestrator", run_orchestrator_node)
    graph.add_node("research", run_research_node)
    graph.add_node("data_analysis", run_data_analysis_node)
    graph.add_node("planning", run_planning_node)
    graph.add_node("communication", run_communication_node)
    graph.add_node("monitoring", run_monitoring_node)

    graph.add_edge(START, "orchestrator")
    graph.add_edge("orchestrator", "research")
    graph.add_edge("research", "data_analysis")
    graph.add_edge("data_analysis", "planning")
    graph.add_edge("planning", "communication")
    graph.add_edge("communication", "monitoring")

    graph.add_conditional_edges(
        "monitoring",
        route_after_monitoring,
        {
            "research": "research",
            "data_analysis": "data_analysis",
            "planning": "planning",
            "communication": "communication",
            END: END,
        },
    )
    return graph.compile()


def build_execution_graph():
    """Compiles the post-approval execution graph invoked ONLY after human approval."""
    graph = StateGraph(FlowPilotState)
    graph.add_node("execution", run_execution_node)
    graph.add_edge(START, "execution")
    graph.add_edge("execution", END)
    return graph.compile()


pre_approval_graph = build_pre_approval_graph()
execution_graph = build_execution_graph()
