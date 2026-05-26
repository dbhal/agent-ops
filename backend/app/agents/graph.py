from langgraph.graph import StateGraph, END

from app.agents.state import ResearchState
from app.agents.planner import planner_node
from app.agents.researcher import researcher_node
from app.agents.analyst import analyst_node
from app.agents.writer import writer_node
from app.agents.critic import critic_node


def route_after_critic(state: ResearchState) -> str:
    if state.get("critic_decision") == "approve":
        return "complete"
    if state.get("iteration", 0) >= state.get("max_iterations", 3):
        return "complete"
    if state.get("critic_decision") == "more_research":
        return "research"
    return "write"


def build_graph() -> StateGraph:
    builder = StateGraph(ResearchState)

    builder.add_node("plan", planner_node)
    builder.add_node("research", researcher_node)
    builder.add_node("analyze", analyst_node)
    builder.add_node("write", writer_node)
    builder.add_node("critique", critic_node)

    builder.set_entry_point("plan")
    builder.add_edge("plan", "research")
    builder.add_edge("research", "analyze")
    builder.add_edge("analyze", "write")
    builder.add_edge("write", "critique")

    builder.add_conditional_edges(
        "critique",
        route_after_critic,
        {
            "complete": END,
            "research": "research",
            "write": "write",
        },
    )

    return builder.compile()


graph = build_graph()
