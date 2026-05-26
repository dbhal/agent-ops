from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ResearchCreate(BaseModel):
    query: str
    max_iterations: int = 3


class ResearchRunResponse(BaseModel):
    id: str
    query: str
    status: str
    iterations: int
    total_input_tokens: int
    total_output_tokens: int
    estimated_cost_usd: float
    duration_seconds: Optional[float]
    created_at: datetime
    completed_at: Optional[datetime]


class ResearchRunDetail(ResearchRunResponse):
    report: Optional[str]
    sub_tasks: Optional[str]
    research_findings: Optional[str]
    analysis: Optional[str]
    critic_feedback: Optional[str]


class AgentTraceResponse(BaseModel):
    id: str
    run_id: str
    agent_name: str
    input_tokens: int
    output_tokens: int
    latency_ms: float
    llm_provider: Optional[str]
    llm_model: Optional[str]
    output_preview: Optional[str]
    error: Optional[str]
    timestamp: datetime


class AgentConfigResponse(BaseModel):
    agent_name: str
    provider: str
    model: str
    temperature: float
    max_tokens: int


class AgentConfigUpdate(BaseModel):
    provider: str
    model: str
    temperature: float = 0.3
    max_tokens: int = 4096


class MetricsSummary(BaseModel):
    total_runs: int
    completed_runs: int
    failed_runs: int
    avg_duration_seconds: Optional[float]
    total_input_tokens: int
    total_output_tokens: int
    total_estimated_cost_usd: float
