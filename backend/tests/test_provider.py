import pytest
from unittest.mock import patch, MagicMock
from app.llm.provider import get_llm, get_agent_config_info, _config_cache
from app.models.database import AgentConfig


@pytest.fixture(autouse=True)
def seed_cache():
    _config_cache["test_agent"] = AgentConfig(
        agent_name="test_agent", provider="openai", model="gpt-4o-mini",
        temperature=0.3, max_tokens=2048,
    )
    yield
    _config_cache.pop("test_agent", None)


def test_get_llm_returns_openai():
    llm = get_llm("test_agent")
    assert llm is not None


def test_get_llm_raises_for_unknown_agent():
    with pytest.raises(ValueError, match="No config found"):
        get_llm("nonexistent_agent")


def test_get_agent_config_info():
    info = get_agent_config_info("test_agent")
    assert info["provider"] == "openai"
    assert info["model"] == "gpt-4o-mini"
    assert info["temperature"] == 0.3


def test_get_agent_config_info_missing():
    info = get_agent_config_info("nonexistent")
    assert info == {}
