import uuid
from datetime import datetime

from sqlalchemy import Column, String, Float, Integer, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


class Base(DeclarativeBase):
    pass


class ResearchRun(Base):
    __tablename__ = "research_runs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    query = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="planning")
    report = Column(Text, nullable=True)
    sub_tasks = Column(Text, nullable=True)
    research_findings = Column(Text, nullable=True)
    analysis = Column(Text, nullable=True)
    critic_feedback = Column(Text, nullable=True)
    iterations = Column(Integer, default=0)
    total_input_tokens = Column(Integer, default=0)
    total_output_tokens = Column(Integer, default=0)
    estimated_cost_usd = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, nullable=True)


class AgentTrace(Base):
    __tablename__ = "agent_traces"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    run_id = Column(String, ForeignKey("research_runs.id"), nullable=False, index=True)
    agent_name = Column(String(20), nullable=False)
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    latency_ms = Column(Float, default=0.0)
    llm_provider = Column(String(20), nullable=True)
    llm_model = Column(String(50), nullable=True)
    output_preview = Column(Text, nullable=True)
    error = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)


class AgentConfig(Base):
    __tablename__ = "agent_config"

    agent_name = Column(String(20), primary_key=True)
    provider = Column(String(20), nullable=False)
    model = Column(String(50), nullable=False)
    temperature = Column(Float, default=0.3)
    max_tokens = Column(Integer, default=4096)


engine = create_async_engine(settings.database_url, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


DEFAULT_AGENT_CONFIGS = [
    AgentConfig(agent_name="planner", provider="openai", model="gpt-4o-mini", temperature=0.4, max_tokens=2048),
    AgentConfig(agent_name="researcher", provider="openai", model="gpt-4o-mini", temperature=0.2, max_tokens=4096),
    AgentConfig(agent_name="analyst", provider="anthropic", model="claude-sonnet-4-20250514", temperature=0.3, max_tokens=4096),
    AgentConfig(agent_name="writer", provider="anthropic", model="claude-sonnet-4-20250514", temperature=0.5, max_tokens=4096),
    AgentConfig(agent_name="critic", provider="anthropic", model="claude-sonnet-4-20250514", temperature=0.2, max_tokens=2048),
]


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        for config in DEFAULT_AGENT_CONFIGS:
            existing = await session.get(AgentConfig, config.agent_name)
            if not existing:
                session.add(config)
        await session.commit()


async def get_session() -> AsyncSession:
    async with async_session() as session:
        yield session
