from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.language_models import BaseChatModel

from app.models.database import async_session, AgentConfig

_PROVIDERS = {
    "openai": lambda model, temp, max_tok: ChatOpenAI(
        model=model, temperature=temp, max_tokens=max_tok,
    ),
    "anthropic": lambda model, temp, max_tok: ChatAnthropic(
        model=model, temperature=temp, max_tokens=max_tok,
    ),
}

_config_cache: dict[str, AgentConfig] = {}


async def load_agent_configs():
    async with async_session() as session:
        from sqlalchemy import select
        result = await session.execute(select(AgentConfig))
        for config in result.scalars().all():
            _config_cache[config.agent_name] = config


def get_llm(agent_name: str) -> BaseChatModel:
    config = _config_cache.get(agent_name)
    if not config:
        raise ValueError(f"No config found for agent '{agent_name}'. Call load_agent_configs() first.")
    factory = _PROVIDERS.get(config.provider)
    if not factory:
        raise ValueError(f"Unknown LLM provider: {config.provider}")
    return factory(config.model, config.temperature, config.max_tokens)


def get_agent_config_info(agent_name: str) -> dict:
    config = _config_cache.get(agent_name)
    if not config:
        return {}
    return {
        "provider": config.provider,
        "model": config.model,
        "temperature": config.temperature,
        "max_tokens": config.max_tokens,
    }


async def refresh_agent_config(agent_name: str):
    async with async_session() as session:
        config = await session.get(AgentConfig, agent_name)
        if config:
            _config_cache[agent_name] = config
