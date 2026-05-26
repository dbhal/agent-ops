import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport

from app.main import app


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health_endpoint(client):
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "AgentOps"


@pytest.mark.asyncio
async def test_list_runs_empty(client):
    response = await client.get("/api/v1/research")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_get_run_not_found(client):
    response = await client.get("/api/v1/research/nonexistent-id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_metrics_endpoint(client):
    response = await client.get("/api/v1/metrics/summary")
    assert response.status_code == 200
    data = response.json()
    assert "total_runs" in data
    assert "total_estimated_cost_usd" in data


@pytest.mark.asyncio
async def test_agent_configs_endpoint(client):
    response = await client.get("/api/v1/config/agents")
    assert response.status_code == 200
    configs = response.json()
    assert isinstance(configs, list)
    assert len(configs) == 5
    agent_names = {c["agent_name"] for c in configs}
    assert agent_names == {"planner", "researcher", "analyst", "writer", "critic"}
