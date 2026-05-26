import time

import structlog
from langchain_core.messages import SystemMessage, HumanMessage

from app.llm.provider import get_llm, get_agent_config_info

logger = structlog.get_logger(__name__)

SYSTEM_PROMPT = """You are a research report writer. Produce a well-structured, professional research report in markdown format.

Report structure:
1. **Executive Summary** - 2-3 sentence overview of key findings
2. **Key Findings** - Detailed findings organized by theme, with source citations
3. **Analysis** - Patterns, implications, and synthesis
4. **Conclusion** - Summary and potential next steps

Rules:
- Use clear, professional language
- Include source citations where available
- Use markdown formatting (headers, bullet points, bold for emphasis)
- Be comprehensive but concise"""


async def writer_node(state: dict) -> dict:
    start = time.time()
    llm = get_llm("writer")
    config_info = get_agent_config_info("writer")

    findings_summary = "\n".join(
        f"- **{f['sub_task']}**: {f['content'][:300]}..."
        for f in state.get("research_findings", [])
    )

    critic_context = ""
    if state.get("critic_feedback"):
        critic_context = f"\n\n**REVISION REQUESTED. Address this feedback:**\n{state['critic_feedback']}\n\n**Previous report to revise:**\n{state.get('report', '')}"

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=(
            f"Research Question: {state['query']}\n\n"
            f"Research Findings:\n{findings_summary}\n\n"
            f"Analysis:\n{state.get('analysis', 'No analysis available.')}"
            f"{critic_context}\n\n"
            "Write the research report."
        )),
    ]

    response = await llm.ainvoke(messages)
    latency_ms = (time.time() - start) * 1000

    input_tokens = response.usage_metadata.get("input_tokens", 0) if response.usage_metadata else 0
    output_tokens = response.usage_metadata.get("output_tokens", 0) if response.usage_metadata else 0

    trace = {
        "agent_name": "writer",
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "latency_ms": round(latency_ms, 2),
        "llm_provider": config_info.get("provider", ""),
        "llm_model": config_info.get("model", ""),
        "output_preview": response.content[:500],
    }

    logger.info("writer_complete", report_length=len(response.content), latency_ms=round(latency_ms, 2))

    return {
        "report": response.content,
        "status": "reviewing",
        "agent_traces": state.get("agent_traces", []) + [trace],
    }
