import json
import pytest
from unittest.mock import patch, AsyncMock, MagicMock


def _make_response(content, input_tokens=100, output_tokens=50):
    resp = MagicMock()
    resp.content = content
    resp.usage_metadata = {"input_tokens": input_tokens, "output_tokens": output_tokens}
    return resp


@pytest.mark.asyncio
async def test_planner_node_parses_json():
    from app.agents.planner import planner_node

    response = _make_response('["Q1?", "Q2?", "Q3?"]')
    mock_llm = AsyncMock()
    mock_llm.ainvoke = AsyncMock(return_value=response)

    with patch("app.agents.planner.get_llm", return_value=mock_llm), \
         patch("app.agents.planner.get_agent_config_info", return_value={"provider": "openai", "model": "gpt-4o-mini"}):
        result = await planner_node({"query": "test query", "agent_traces": []})

    assert result["sub_tasks"] == ["Q1?", "Q2?", "Q3?"]
    assert result["status"] == "researching"
    assert len(result["agent_traces"]) == 1


@pytest.mark.asyncio
async def test_planner_fallback_on_bad_json():
    from app.agents.planner import planner_node

    response = _make_response("This is not valid JSON")
    mock_llm = AsyncMock()
    mock_llm.ainvoke = AsyncMock(return_value=response)

    with patch("app.agents.planner.get_llm", return_value=mock_llm), \
         patch("app.agents.planner.get_agent_config_info", return_value={"provider": "openai", "model": "gpt-4o-mini"}):
        result = await planner_node({"query": "test query", "agent_traces": []})

    assert result["sub_tasks"] == ["test query"]


@pytest.mark.asyncio
async def test_critic_approve():
    from app.agents.critic import critic_node

    response = _make_response('{"decision": "approve", "feedback": "Looks good"}')
    mock_llm = AsyncMock()
    mock_llm.ainvoke = AsyncMock(return_value=response)

    with patch("app.agents.critic.get_llm", return_value=mock_llm), \
         patch("app.agents.critic.get_agent_config_info", return_value={"provider": "anthropic", "model": "claude-sonnet-4-20250514"}):
        result = await critic_node({
            "query": "test", "report": "report content",
            "research_findings": [], "iteration": 0, "agent_traces": [],
        })

    assert result["critic_decision"] == "approve"
    assert result["iteration"] == 1


@pytest.mark.asyncio
async def test_critic_revise():
    from app.agents.critic import critic_node

    response = _make_response('{"decision": "revise_report", "feedback": "Needs more depth"}')
    mock_llm = AsyncMock()
    mock_llm.ainvoke = AsyncMock(return_value=response)

    with patch("app.agents.critic.get_llm", return_value=mock_llm), \
         patch("app.agents.critic.get_agent_config_info", return_value={"provider": "anthropic", "model": "claude-sonnet-4-20250514"}):
        result = await critic_node({
            "query": "test", "report": "report content",
            "research_findings": [], "iteration": 0, "agent_traces": [],
        })

    assert result["critic_decision"] == "revise_report"
    assert result["critic_feedback"] == "Needs more depth"


@pytest.mark.asyncio
async def test_analyst_returns_analysis():
    from app.agents.analyst import analyst_node

    response = _make_response("Analysis: The findings show...")
    mock_llm = AsyncMock()
    mock_llm.ainvoke = AsyncMock(return_value=response)

    with patch("app.agents.analyst.get_llm", return_value=mock_llm), \
         patch("app.agents.analyst.get_agent_config_info", return_value={"provider": "anthropic", "model": "claude-sonnet-4-20250514"}):
        result = await analyst_node({
            "query": "test", "research_findings": [
                {"sub_task": "q1", "sources": ["url"], "content": "finding"}
            ], "agent_traces": [],
        })

    assert "Analysis" in result["analysis"]
    assert result["status"] == "writing"


@pytest.mark.asyncio
async def test_writer_returns_report():
    from app.agents.writer import writer_node

    response = _make_response("# Research Report\n\nFindings here...")
    mock_llm = AsyncMock()
    mock_llm.ainvoke = AsyncMock(return_value=response)

    with patch("app.agents.writer.get_llm", return_value=mock_llm), \
         patch("app.agents.writer.get_agent_config_info", return_value={"provider": "anthropic", "model": "claude-sonnet-4-20250514"}):
        result = await writer_node({
            "query": "test", "research_findings": [], "analysis": "analysis text",
            "critic_feedback": "", "report": "", "agent_traces": [],
        })

    assert "Research Report" in result["report"]
    assert result["status"] == "reviewing"
