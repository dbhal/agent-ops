from typing import TypedDict, Literal


class ResearchState(TypedDict, total=False):
    query: str
    run_id: str
    sub_tasks: list[str]
    research_findings: list[dict]
    analysis: str
    report: str
    critic_decision: Literal["approve", "revise_report", "more_research"]
    critic_feedback: str
    iteration: int
    max_iterations: int
    status: str
    agent_traces: list[dict]
    errors: list[str]
