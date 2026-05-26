from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import structlog

from app.config import settings
from app.models.database import init_db
from app.llm.provider import load_agent_configs
from app.api.routes import router
from app.api.sse import sse_router
from app.utils.logging import setup_logging

setup_logging()
logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("agentops_starting")
    await init_db()
    await load_agent_configs()
    logger.info("agentops_ready")
    yield
    logger.info("agentops_shutdown")


app = FastAPI(
    title="AgentOps",
    description="Multi-Agent AI Research Team with LangGraph Orchestration",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")
app.include_router(sse_router, prefix="/api/v1")


@app.get("/api/v1/health")
async def health_check():
    from datetime import datetime
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "AgentOps",
        "version": "1.0.0",
    }
