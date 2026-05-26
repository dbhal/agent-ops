import json
import time

import structlog
from langchain_core.messages import SystemMessage, HumanMessage

from app.llm.provider import get_llm, get_agent_config_info

logger = structlog.get_logger(__name__)

SYSTEM_PROMPT = """You are a research planning agent. Your job is to break down a complex research question into 3-5 specific, searchable sub-questions.

Rules:
- Each sub-question should be independently searchable on the web
- Cover different angles of the main question
- Be specific enough to get useful search results
- Output ONLY a JSON array of strings, nothing else

Example output:
["What is the current market size of electric vehicles globally?", "What are the main technical barriers to EV battery technology?", "How do government policies affect EV adoption rates?"]"""


async def planner_node(state: dict) -> dict:
    start = time.time()
    llm = get_llm("planner")
    config_info = get_agent_config_info("planner")

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"Break this research question into sub-tasks:\n\n{state['query']}"),
    ]

    response = await llm.ainvoke(messages)
    latency_ms = (time.time() - start) * 1000

    try:
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        sub_tasks = json.loads(content)
    except (json.JSONDecodeError, IndexError):
        sub_tasks = [state["query"]]

    input_tokens = response.usage_metadata.get("input_tokens", 0) if response.usage_metadata else 0
    output_tokens = response.usage_metadata.get("output_tokens", 0) if response.usage_metadata else 0

    trace = {
        "agent_name": "planner",
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "latency_ms": round(latency_ms, 2),
        "llm_provider": config_info.get("provider", ""),
        "llm_model": config_info.get("model", ""),
        "output_preview": json.dumps(sub_tasks)[:500],
    }

    logger.info("planner_complete", sub_tasks_count=len(sub_tasks), latency_ms=round(latency_ms, 2))

    return {
        "sub_tasks": sub_tasks,
        "status": "researching",
        "agent_traces": state.get("agent_traces", []) + [trace],
    }
