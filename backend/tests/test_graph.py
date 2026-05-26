from app.agents.graph import build_graph, route_after_critic


def test_graph_compiles():
    graph = build_graph()
    assert graph is not None
    node_names = list(graph.nodes.keys())
    assert "plan" in node_names
    assert "research" in node_names
    assert "analyze" in node_names
    assert "write" in node_names
    assert "critique" in node_names


def test_route_approve():
    state = {"critic_decision": "approve", "iteration": 1, "max_iterations": 3}
    assert route_after_critic(state) == "complete"


def test_route_revise():
    state = {"critic_decision": "revise_report", "iteration": 1, "max_iterations": 3}
    assert route_after_critic(state) == "write"


def test_route_more_research():
    state = {"critic_decision": "more_research", "iteration": 1, "max_iterations": 3}
    assert route_after_critic(state) == "research"


def test_route_max_iterations_forces_complete():
    state = {"critic_decision": "revise_report", "iteration": 3, "max_iterations": 3}
    assert route_after_critic(state) == "complete"


def test_route_max_iterations_with_more_research():
    state = {"critic_decision": "more_research", "iteration": 5, "max_iterations": 3}
    assert route_after_critic(state) == "complete"
