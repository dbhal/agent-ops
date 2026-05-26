import time

import structlog
from langchain_core.messages import SystemMessage, HumanMessage

from app.llm.provider import get_llm, get_agent_config_info

logger = structlog.get_logger(__name__)

SYSTEM_PROMPT = """You are an analyst agent. Your job is to synthesize research findings into a coherent analysis.

Rules:
- Identify common themes and patterns across findings
- Note contradictions or conflicting information between sources
- Highlight gaps in the research
- Assess the reliability of different sources
- Output a structured markdown analysis with clear sections"""


async def analyst_node(state: dict) -> dict:
    start = time.time()
    llm = get_llm("analyst")
    config_info = get_agent_config_info("analyst")

    findings_text = "\n\n---\n\n".join(
        f"### Sub-task: {f['sub_task']}\n\n{f['content']}\n\nSources: {', '.join(f['sources'])}"
        for f in state.get("research_findings", [])
    )

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"Original question: {state['query']}\n\nResearch Findings:\n\n{findings_text}\n\nProvide your analysis."),
    ]

    response = await llm.ainvoke(messages)
    latency_ms = (time.time() - start) * 1000

    input_tokens = response.usage_metadata.get("input_tokens", 0) if response.usage_metadata else 0
    output_tokens = response.usage_metadata.get("output_tokens", 0) if response.usage_metadata else 0

    trace = {
        "agent_name": "analyst",
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "latency_ms": round(latency_ms, 2),
        "llm_provider": config_info.get("provider", ""),
        "llm_model": config_info.get("model", ""),
        "output_preview": response.content[:500],
    }

    logger.info("analyst_complete", latency_ms=round(latency_ms, 2))

    return {
        "analysis": response.content,
        "status": "writing",
        "agent_traces": state.get("agent_traces", []) + [trace],
    }
