import asyncio
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_session, ResearchRun, AgentTrace, AgentConfig
from app.models.schemas import (
    ResearchCreate, ResearchRunResponse, ResearchRunDetail,
    AgentTraceResponse, AgentConfigResponse, AgentConfigUpdate, MetricsSummary,
)
from app.services.run_manager import execute_run
from app.llm.provider import refresh_agent_config

router = APIRouter()


@router.post("/research", status_code=201)
async def create_research(req: ResearchCreate):
    run_id = str(uuid.uuid4())
    asyncio.create_task(execute_run(run_id, req.query, req.max_iterations))
    return {"run_id": run_id, "status": "planning"}


@router.get("/research", response_model=list[ResearchRunResponse])
async def list_runs(
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(ResearchRun).order_by(desc(ResearchRun.created_at)).offset(offset).limit(limit)
    )
    runs = result.scalars().all()
    return [_run_to_response(r) for r in runs]


@router.get("/research/{run_id}", response_model=ResearchRunDetail)
async def get_run(run_id: str, session: AsyncSession = Depends(get_session)):
    run = await session.get(ResearchRun, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return _run_to_detail(run)


@router.delete("/research/{run_id}")
async def delete_run(run_id: str, session: AsyncSession = Depends(get_session)):
    run = await session.get(ResearchRun, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    await session.execute(
        AgentTrace.__table__.delete().where(AgentTrace.run_id == run_id)
    )
    await session.delete(run)
    await session.commit()
    return {"status": "deleted"}


@router.get("/research/{run_id}/traces", response_model=list[AgentTraceResponse])
async def get_run_traces(run_id: str, session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(AgentTrace).where(AgentTrace.run_id == run_id).order_by(AgentTrace.timestamp)
    )
    return [_trace_to_response(t) for t in result.scalars().all()]


@router.get("/config/agents", response_model=list[AgentConfigResponse])
async def list_agent_configs(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(AgentConfig))
    return [
        AgentConfigResponse(
            agent_name=c.agent_name, provider=c.provider, model=c.model,
            temperature=c.temperature, max_tokens=c.max_tokens,
        )
        for c in result.scalars().all()
    ]


@router.put("/config/agents/{agent_name}", response_model=AgentConfigResponse)
async def update_agent_config(
    agent_name: str, update: AgentConfigUpdate, session: AsyncSession = Depends(get_session),
):
    config = await session.get(AgentConfig, agent_name)
    if not config:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_name}' not found")
    config.provider = update.provider
    config.model = update.model
    config.temperature = update.temperature
    config.max_tokens = update.max_tokens
    await session.commit()
    await refresh_agent_config(agent_name)
    return AgentConfigResponse(
        agent_name=config.agent_name, provider=config.provider, model=config.model,
        temperature=config.temperature, max_tokens=config.max_tokens,
    )


@router.get("/metrics/summary", response_model=MetricsSummary)
async def get_metrics(session: AsyncSession = Depends(get_session)):
    total = await session.scalar(select(func.count(ResearchRun.id)))
    completed = await session.scalar(
        select(func.count(ResearchRun.id)).where(ResearchRun.status == "complete")
    )
    failed = await session.scalar(
        select(func.count(ResearchRun.id)).where(ResearchRun.status == "failed")
    )
    avg_dur = await session.scalar(
        select(func.avg(ResearchRun.duration_seconds)).where(ResearchRun.status == "complete")
    )
    total_in = await session.scalar(select(func.sum(ResearchRun.total_input_tokens))) or 0
    total_out = await session.scalar(select(func.sum(ResearchRun.total_output_tokens))) or 0
    total_cost = await session.scalar(select(func.sum(ResearchRun.estimated_cost_usd))) or 0.0

    return MetricsSummary(
        total_runs=total or 0,
        completed_runs=completed or 0,
        failed_runs=failed or 0,
        avg_duration_seconds=round(avg_dur, 2) if avg_dur else None,
        total_input_tokens=total_in,
        total_output_tokens=total_out,
        total_estimated_cost_usd=round(total_cost, 6),
    )


def _run_to_response(run: ResearchRun) -> ResearchRunResponse:
    return ResearchRunResponse(
        id=run.id, query=run.query, status=run.status, iterations=run.iterations,
        total_input_tokens=run.total_input_tokens, total_output_tokens=run.total_output_tokens,
        estimated_cost_usd=run.estimated_cost_usd, duration_seconds=run.duration_seconds,
        created_at=run.created_at, completed_at=run.completed_at,
    )


def _run_to_detail(run: ResearchRun) -> ResearchRunDetail:
    return ResearchRunDetail(
        id=run.id, query=run.query, status=run.status, iterations=run.iterations,
        total_input_tokens=run.total_input_tokens, total_output_tokens=run.total_output_tokens,
        estimated_cost_usd=run.estimated_cost_usd, duration_seconds=run.duration_seconds,
        created_at=run.created_at, completed_at=run.completed_at,
        report=run.report, sub_tasks=run.sub_tasks, research_findings=run.research_findings,
        analysis=run.analysis, critic_feedback=run.critic_feedback,
    )


def _trace_to_response(t: AgentTrace) -> AgentTraceResponse:
    return AgentTraceResponse(
        id=t.id, run_id=t.run_id, agent_name=t.agent_name,
        input_tokens=t.input_tokens, output_tokens=t.output_tokens,
        latency_ms=t.latency_ms, llm_provider=t.llm_provider, llm_model=t.llm_model,
        output_preview=t.output_preview, error=t.error, timestamp=t.timestamp,
    )
