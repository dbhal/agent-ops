# AgentOps

Multi-agent AI research system where 5 specialized agents collaborate via LangGraph to answer complex questions. A React dashboard provides real-time monitoring of agent execution, token usage, costs, and generated reports.

```
React Dashboard  <──── SSE Stream ────>  FastAPI Backend
 (Vite + Tailwind)                            │
                                        LangGraph Engine
                                              │
                            ┌─────────────────┼─────────────────┐
                            v                 v                 v
                         Planner  ──>  Researcher  ──>  Analyst
                                       (Tavily)           │
                                                        Writer
                                                          │
                                                        Critic
                                                       /      \
                                                approve     revise
                                                  │       (loop back)
                                                 END
```

## Agents

| Agent | Role | Default LLM |
|-------|------|-------------|
| **Planner** | Decomposes query into 3-5 searchable sub-tasks | GPT-4o-mini |
| **Researcher** | Web search via Tavily API, summarizes findings per sub-task | GPT-4o-mini |
| **Analyst** | Synthesizes findings, identifies patterns and contradictions | Claude Sonnet |
| **Writer** | Produces structured markdown report with executive summary | Claude Sonnet |
| **Critic** | Reviews report quality, decides: approve / revise / more research | Claude Sonnet |

The critic creates a feedback loop — if the report needs work, execution routes back to the writer or researcher. Max 3 iterations prevents infinite loops.

## Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| Orchestration | LangGraph | State graph with conditional routing, built for agent loops |
| Backend | FastAPI + Uvicorn | Async-first, native SSE support |
| Database | SQLite + aiosqlite | Zero config, no Docker needed |
| Frontend | React 19 + Vite + Tailwind v4 | Fast dev server, modern tooling |
| Streaming | Server-Sent Events | Unidirectional, auto-reconnect, simpler than WebSocket |
| Search | Tavily API | Purpose-built search API for AI agents |
| LLMs | OpenAI + Anthropic | Both via LangChain abstractions, configurable per-agent |

## Project Structure

```
AgentOps/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app with lifespan
│   │   ├── config.py            # Pydantic Settings
│   │   ├── agents/
│   │   │   ├── state.py         # ResearchState TypedDict
│   │   │   ├── graph.py         # LangGraph StateGraph (5 nodes + conditional edges)
│   │   │   ├── planner.py       # Query decomposition
│   │   │   ├── researcher.py    # Tavily search + summarization
│   │   │   ├── analyst.py       # Cross-finding synthesis
│   │   │   ├── writer.py        # Report generation
│   │   │   └── critic.py        # Quality review + routing decision
│   │   ├── llm/
│   │   │   └── provider.py      # Multi-provider abstraction (OpenAI/Anthropic)
│   │   ├── tools/
│   │   │   └── tavily_search.py # Web search with mock fallback
│   │   ├── api/
│   │   │   ├── routes.py        # REST endpoints
│   │   │   └── sse.py           # SSE streaming endpoint
│   │   ├── models/
│   │   │   ├── database.py      # SQLAlchemy models (3 tables)
│   │   │   └── schemas.py       # Pydantic request/response models
│   │   └── services/
│   │       ├── run_manager.py   # Orchestrates graph execution + persistence
│   │       └── event_bus.py     # Async pub/sub for SSE events
│   ├── tests/                   # 21 tests (graph, agents, provider, API)
│   └── scripts/
│       └── seed_demo.py         # Seed DB with demo research runs
└── frontend/
    └── src/
        ├── pages/
        │   ├── Dashboard.jsx    # Stats cards + recent runs
        │   ├── NewResearch.jsx  # Query form + iteration slider
        │   ├── RunDetail.jsx    # Live 3-panel execution view
        │   └── RunHistory.jsx   # Sortable history table
        ├── components/
        │   ├── AgentFlowGraph.jsx  # Custom SVG graph visualization
        │   ├── ExecutionLog.jsx    # Color-coded streaming log
        │   ├── MetricsPanel.jsx    # Token/cost/latency breakdown
        │   └── ReportViewer.jsx    # Markdown report renderer
        └── services/
            └── researchService.js  # API client + SSE stream handler
```

## Database Schema

Three SQLite tables:

- **research_runs** — query, status, report, sub_tasks (JSON), research_findings (JSON), analysis, critic_feedback, token counts, cost, timestamps
- **agent_traces** — per-agent execution records: tokens, latency, provider, model, output preview
- **agent_config** — runtime-configurable LLM settings per agent (provider, model, temperature, max_tokens)

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/v1/research` | Start new research run (background task) |
| `GET` | `/api/v1/research` | List all runs (paginated) |
| `GET` | `/api/v1/research/{id}` | Full run details + report |
| `DELETE` | `/api/v1/research/{id}` | Delete a run |
| `GET` | `/api/v1/research/{id}/stream` | SSE real-time execution events |
| `GET` | `/api/v1/research/{id}/traces` | Agent traces for a run |
| `GET` | `/api/v1/config/agents` | Get all agent LLM configs |
| `PUT` | `/api/v1/config/agents/{name}` | Update agent LLM config at runtime |
| `GET` | `/api/v1/metrics/summary` | Aggregate stats (runs, tokens, cost) |
| `GET` | `/api/v1/health` | Health check |

## Screenshots

### Dashboard
Stats cards showing total runs, avg duration, token usage, and cost. Recent runs with status badges and duration.

![Dashboard](screenshots/01_dashboard.png)

### New Research
Query input with example prompts and max iterations slider (Quick 1 to Thorough 5).

![New Research](screenshots/02_new_research.png)

### Run Detail
Three-panel live monitoring: Agent flow graph (left), execution log (center), metrics panel (right). Report viewer below with rendered markdown.

![Run Detail](screenshots/03_run_detail.png)

### Run History
Sortable table of all runs with status, iterations, duration, cost, and delete support.

![Run History](screenshots/04_run_history.png)

### API Endpoints

Health check, metrics summary, agent configs, and research runs — all returning live JSON.

![API Health](screenshots/05_api_health.png)

![API Metrics](screenshots/06_api_metrics.png)

![Agent Configs](screenshots/07_agent_configs.png)

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- API keys: OpenAI, Anthropic, Tavily (optional — falls back to mock search)

### Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt

# Copy and fill in API keys
cp ../.env.example .env

# Run tests
pytest tests/ -v

# Seed demo data (optional)
python -m scripts.seed_demo

# Start server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The dashboard opens at `http://localhost:5173` and proxies API requests to the backend.

### Environment Variables

```
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
TAVILY_API_KEY=tvly-...            # Optional: mock search used if missing
DATABASE_URL=sqlite+aiosqlite:///./agentops.db
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:5173
```

## How It Works

1. User submits a research query via the dashboard
2. Backend creates a research run record and starts graph execution as a background task
3. **Planner** decomposes the query into 3-5 searchable sub-tasks
4. **Researcher** searches the web (Tavily) for each sub-task and summarizes findings
5. **Analyst** synthesizes all findings into a coherent analysis
6. **Writer** produces a structured markdown report
7. **Critic** evaluates the report and decides:
   - **approve** — report is complete, execution ends
   - **revise_report** — routes back to Writer with feedback
   - **more_research** — routes back to Researcher for additional search
8. Each agent step emits SSE events that the dashboard consumes in real-time
9. Final state (report, traces, costs) is persisted to SQLite

## Testing

```bash
cd backend
pytest tests/ -v
```

```
tests/test_agents.py    — 6 tests (planner, critic, analyst, writer)
tests/test_api.py       — 5 tests (health, list, get, metrics, configs)
tests/test_graph.py     — 6 tests (compilation, routing logic)
tests/test_provider.py  — 4 tests (LLM provider abstraction)
────────────────────────────────────────────────
21 passed
```

## Cost Tracking

Token usage and cost are tracked per-agent and per-run:

| Model | Input (per 1M tokens) | Output (per 1M tokens) |
|-------|----------------------|----------------------|
| GPT-4o-mini | $0.15 | $0.60 |
| Claude Sonnet | $3.00 | $15.00 |

Costs are estimated server-side from token counts in usage metadata and displayed in the dashboard metrics panel.
