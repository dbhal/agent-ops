import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.models.database import Base


@pytest_asyncio.fixture
async def test_db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session
    await engine.dispose()


@pytest.fixture
def mock_llm_response():
    response = MagicMock()
    response.content = "test response"
    response.usage_metadata = {"input_tokens": 100, "output_tokens": 50}
    return response


@pytest.fixture
def mock_llm(mock_llm_response):
    llm = AsyncMock()
    llm.ainvoke = AsyncMock(return_value=mock_llm_response)
    return llm
