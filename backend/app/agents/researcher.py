import time

import structlog
from langchain_core.messages import SystemMessage, HumanMessage

from app.llm.provider import get_llm, get_agent_config_info
from app.tools.tavily_search import tavily_search

logger = structlog.get_logger(__name__)

SYSTEM_PROMPT = """You are a research agent. Given a sub-question and search results, extract and summarize the most relevant facts.

Rules:
- Focus on factual, verifiable information
- Cite the source URL for key claims
- Be concise but thorough
- If search results are insufficient, note what information is missing
- Output a clear markdown summary"""


async def researcher_node(state: dict) -> dict:
    start = time.time()
    llm = get_llm("researcher")
    config_info = get_agent_config_info("researcher")
    findings = []
    total_input = 0
    total_output = 0

    sub_tasks = state.get("sub_tasks", [])

    for i, task in enumerate(sub_tasks):
        search_results = await tavily_search(task, max_results=3)

        sources_text = "\n\n".join(
            f"**Source: {r['title']}** ({r['url']})\n{r['content']}"
            for r in search_results
        )

        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=f"Sub-question: {task}\n\nSearch Results:\n{sources_text}\n\nSummarize the relevant findings."),
        ]

        response = await llm.ainvoke(messages)

        if response.usage_metadata:
            total_input += response.usage_metadata.get("input_tokens", 0)
            total_output += response.usage_metadata.get("output_tokens", 0)

        findings.append({
            "sub_task": task,
            "sources": [r["url"] for r in search_results],
            "content": response.content,
        })

        logger.info("researcher_subtask_complete", index=i + 1, total=len(sub_tasks), task=task[:60])

    latency_ms = (time.time() - start) * 1000

    trace = {
        "agent_name": "researcher",
        "input_tokens": total_input,
        "output_tokens": total_output,
        "latency_ms": round(latency_ms, 2),
        "llm_provider": config_info.get("provider", ""),
        "llm_model": config_info.get("model", ""),
        "output_preview": f"Researched {len(findings)} sub-tasks with {sum(len(f['sources']) for f in findings)} sources",
    }

    logger.info("researcher_complete", findings_count=len(findings), latency_ms=round(latency_ms, 2))

    return {
        "research_findings": findings,
        "status": "analyzing",
        "agent_traces": state.get("agent_traces", []) + [trace],
    }
