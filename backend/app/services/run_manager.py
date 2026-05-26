import asyncio
import json
import time
import uuid
from datetime import datetime

import structlog

from app.agents.graph import graph
from app.models.database import async_session, ResearchRun, AgentTrace
from app.services.event_bus import event_bus

logger = structlog.get_logger(__name__)

COST_PER_MILLION = {
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "claude-sonnet-4-20250514": {"input": 3.00, "output": 15.00},
}


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    rates = COST_PER_MILLION.get(model, {"input": 1.0, "output": 3.0})
    return (input_tokens * rates["input"] + output_tokens * rates["output"]) / 1_000_000


async def execute_run(run_id: str, query: str, max_iterations: int = 3):
    start_time = time.time()

    async with async_session() as session:
        run = ResearchRun(id=run_id, query=query, status="planning")
        session.add(run)
        await session.commit()

    await event_bus.emit(run_id, "run_started", {"run_id": run_id, "query": query})

    initial_state = {
        "query": query,
        "run_id": run_id,
        "sub_tasks": [],
        "research_findings": [],
        "analysis": "",
        "report": "",
        "critic_decision": "",
        "critic_feedback": "",
        "iteration": 0,
        "max_iterations": max_iterations,
        "status": "planning",
        "agent_traces": [],
        "errors": [],
    }

    try:
        prev_traces_count = 0
        final_state = None

        async for step in graph.astream(initial_state):
            node_name = list(step.keys())[0]
            node_output = step[node_name]

            current_status = node_output.get("status", "")
            if current_status:
                await event_bus.emit(run_id, "status_update", {"status": current_status})

            traces = node_output.get("agent_traces", [])
            if len(traces) > prev_traces_count:
                new_trace = traces[-1]
                await event_bus.emit(run_id, "agent_complete", {
                    "agent": new_trace["agent_name"],
                    "latency_ms": new_trace["latency_ms"],
                    "input_tokens": new_trace["input_tokens"],
                    "output_tokens": new_trace["output_tokens"],
                    "provider": new_trace.get("llm_provider", ""),
                    "model": new_trace.get("llm_model", ""),
                    "output_preview": new_trace.get("output_preview", ""),
                })
                prev_traces_count = len(traces)

            if node_output.get("critic_decision"):
                await event_bus.emit(run_id, "critic_decision", {
                    "decision": node_output["critic_decision"],
                    "feedback": node_output.get("critic_feedback", ""),
                    "iteration": node_output.get("iteration", 0),
                })

            final_state = {**initial_state, **node_output} if not final_state else {**final_state, **node_output}

        duration = time.time() - start_time

        total_input = sum(t.get("input_tokens", 0) for t in final_state.get("agent_traces", []))
        total_output = sum(t.get("output_tokens", 0) for t in final_state.get("agent_traces", []))
        total_cost = sum(
            estimate_cost(t.get("llm_model", ""), t.get("input_tokens", 0), t.get("output_tokens", 0))
            for t in final_state.get("agent_traces", [])
        )

        async with async_session() as session:
            run = await session.get(ResearchRun, run_id)
            run.status = "complete"
            run.report = final_state.get("report", "")
            run.sub_tasks = json.dumps(final_state.get("sub_tasks", []))
            run.research_findings = json.dumps(final_state.get("research_findings", []), default=str)
            run.analysis = final_state.get("analysis", "")
            run.critic_feedback = final_state.get("critic_feedback", "")
            run.iterations = final_state.get("iteration", 0)
            run.total_input_tokens = total_input
            run.total_output_tokens = total_output
            run.estimated_cost_usd = round(total_cost, 6)
            run.completed_at = datetime.utcnow()
            run.duration_seconds = round(duration, 2)

            for trace_data in final_state.get("agent_traces", []):
                trace = AgentTrace(
                    id=str(uuid.uuid4()),
                    run_id=run_id,
                    agent_name=trace_data["agent_name"],
                    input_tokens=trace_data.get("input_tokens", 0),
                    output_tokens=trace_data.get("output_tokens", 0),
                    latency_ms=trace_data.get("latency_ms", 0),
                    llm_provider=trace_data.get("llm_provider", ""),
                    llm_model=trace_data.get("llm_model", ""),
                    output_preview=trace_data.get("output_preview", ""),
                )
                session.add(trace)

            await session.commit()

        await event_bus.emit(run_id, "run_complete", {
            "run_id": run_id,
            "duration_seconds": round(duration, 2),
            "total_input_tokens": total_input,
            "total_output_tokens": total_output,
            "estimated_cost_usd": round(total_cost, 6),
            "iterations": final_state.get("iteration", 0),
        })

        logger.info("run_complete", run_id=run_id, duration=round(duration, 2), cost=round(total_cost, 6))

    except Exception as e:
        logger.error("run_failed", run_id=run_id, error=str(e))

        async with async_session() as session:
            run = await session.get(ResearchRun, run_id)
            if run:
                run.status = "failed"
                run.duration_seconds = round(time.time() - start_time, 2)
                await session.commit()

        await event_bus.emit(run_id, "run_failed", {"run_id": run_id, "error": str(e)})
