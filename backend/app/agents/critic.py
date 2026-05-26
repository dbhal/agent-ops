import json
import time

import structlog
from langchain_core.messages import SystemMessage, HumanMessage

from app.llm.provider import get_llm, get_agent_config_info

logger = structlog.get_logger(__name__)

SYSTEM_PROMPT = """You are a research report critic. Evaluate the report for quality and completeness.

Assess:
1. **Completeness** - Does it address the original question fully?
2. **Accuracy** - Are claims supported by the cited sources?
3. **Structure** - Is it well-organized and easy to follow?
4. **Depth** - Is the analysis sufficiently deep?

Respond with ONLY valid JSON:
{
  "decision": "approve" | "revise_report" | "more_research",
  "feedback": "Specific feedback on what needs improvement (if not approving)"
}

- Use "approve" if the report is good enough to deliver
- Use "revise_report" if the writing needs improvement but the research is sufficient
- Use "more_research" if critical information is missing and more web searches are needed"""


async def critic_node(state: dict) -> dict:
    start = time.time()
    llm = get_llm("critic")
    config_info = get_agent_config_info("critic")

    iteration = state.get("iteration", 0) + 1

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=(
            f"Original Question: {state['query']}\n\n"
            f"Report (iteration {iteration}):\n{state.get('report', '')}\n\n"
            f"Number of research sources used: {sum(len(f.get('sources', [])) for f in state.get('research_findings', []))}\n\n"
            "Evaluate this report."
        )),
    ]

    response = await llm.ainvoke(messages)
    latency_ms = (time.time() - start) * 1000

    try:
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        result = json.loads(content)
        decision = result.get("decision", "approve")
        feedback = result.get("feedback", "")
    except (json.JSONDecodeError, IndexError):
        decision = "approve"
        feedback = "Could not parse critic response, auto-approving."

    if decision not in ("approve", "revise_report", "more_research"):
        decision = "approve"

    input_tokens = response.usage_metadata.get("input_tokens", 0) if response.usage_metadata else 0
    output_tokens = response.usage_metadata.get("output_tokens", 0) if response.usage_metadata else 0

    trace = {
        "agent_name": "critic",
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "latency_ms": round(latency_ms, 2),
        "llm_provider": config_info.get("provider", ""),
        "llm_model": config_info.get("model", ""),
        "output_preview": json.dumps({"decision": decision, "feedback": feedback[:200]}),
    }

    logger.info("critic_complete", decision=decision, iteration=iteration, latency_ms=round(latency_ms, 2))

    return {
        "critic_decision": decision,
        "critic_feedback": feedback,
        "iteration": iteration,
        "status": "complete" if decision == "approve" else state.get("status", "reviewing"),
        "agent_traces": state.get("agent_traces", []) + [trace],
    }
