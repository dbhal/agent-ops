"""Seed the database with demo research runs for showcase purposes."""
import asyncio
import json
import uuid
from datetime import datetime, timedelta

from app.models.database import init_db, async_session, ResearchRun, AgentTrace


DEMO_RUNS = [
    {
        "query": "What are the latest breakthroughs in quantum computing and their implications for cryptography?",
        "status": "complete",
        "sub_tasks": [
            "What are the most recent quantum computing hardware milestones in 2024-2025?",
            "How do current quantum algorithms threaten RSA and ECC encryption?",
            "What post-quantum cryptography standards has NIST finalized?",
            "Which companies are leading the quantum computing race?",
        ],
        "analysis": "Quantum computing has reached a critical inflection point. IBM's 1000+ qubit processors and Google's error-correction breakthroughs suggest practical quantum advantage is closer than previously estimated. The cryptographic implications are significant: Shor's algorithm could theoretically break RSA-2048 within the next decade, accelerating the urgency for post-quantum migration.",
        "report": "# Quantum Computing & Cryptography: 2025 Landscape\n\n## Executive Summary\nQuantum computing advances are accelerating, with major milestones in error correction and qubit counts. This creates both opportunities and urgent challenges for cryptographic security.\n\n## Key Findings\n- IBM achieved 1,121 qubits with Condor processor\n- Google demonstrated below-threshold error correction\n- NIST finalized ML-KEM and ML-DSA as post-quantum standards\n- Estimated timeline for cryptographically-relevant quantum computers: 2030-2035\n\n## Analysis\nThe race between quantum capability and post-quantum migration is tightening. Organizations should begin hybrid cryptographic approaches immediately.\n\n## Conclusion\nPost-quantum cryptography adoption is no longer optional. A phased migration strategy starting with inventory assessment is recommended.",
        "iterations": 2,
        "duration_seconds": 45.3,
        "traces": [
            {"agent": "planner", "provider": "openai", "model": "gpt-4o-mini", "in_tok": 320, "out_tok": 180, "latency": 1200},
            {"agent": "researcher", "provider": "openai", "model": "gpt-4o-mini", "in_tok": 2400, "out_tok": 1800, "latency": 12500},
            {"agent": "analyst", "provider": "anthropic", "model": "claude-sonnet-4-20250514", "in_tok": 3200, "out_tok": 900, "latency": 4200},
            {"agent": "writer", "provider": "anthropic", "model": "claude-sonnet-4-20250514", "in_tok": 4100, "out_tok": 1600, "latency": 6800},
            {"agent": "critic", "provider": "anthropic", "model": "claude-sonnet-4-20250514", "in_tok": 2800, "out_tok": 200, "latency": 2100},
            {"agent": "writer", "provider": "anthropic", "model": "claude-sonnet-4-20250514", "in_tok": 4500, "out_tok": 1800, "latency": 7200},
            {"agent": "critic", "provider": "anthropic", "model": "claude-sonnet-4-20250514", "in_tok": 3000, "out_tok": 150, "latency": 1800},
        ],
    },
    {
        "query": "Compare the effectiveness of transformer-based vs diffusion-based models for text-to-image generation",
        "status": "complete",
        "sub_tasks": [
            "How do transformer architectures generate images from text?",
            "What are the key diffusion model architectures for text-to-image?",
            "What benchmarks compare quality, speed, and diversity?",
        ],
        "analysis": "Both paradigms have distinct strengths. Diffusion models (Stable Diffusion, DALL-E 3) excel at photorealism and fine detail, while transformer-based approaches (Parti, eDiff-I) offer faster inference and better text adherence. Hybrid architectures are emerging as the most promising direction.",
        "report": "# Transformer vs Diffusion Models for Text-to-Image\n\n## Executive Summary\nThe text-to-image landscape has bifurcated into transformer and diffusion approaches, each with distinct advantages.\n\n## Key Findings\n- Diffusion models achieve higher FID scores on photorealism benchmarks\n- Transformers show 3-5x faster inference times\n- Hybrid approaches (e.g., DiT) combine strengths of both\n\n## Conclusion\nThe field is converging toward hybrid architectures that leverage transformer efficiency with diffusion quality.",
        "iterations": 1,
        "duration_seconds": 32.7,
        "traces": [
            {"agent": "planner", "provider": "openai", "model": "gpt-4o-mini", "in_tok": 280, "out_tok": 150, "latency": 980},
            {"agent": "researcher", "provider": "openai", "model": "gpt-4o-mini", "in_tok": 1800, "out_tok": 1400, "latency": 9800},
            {"agent": "analyst", "provider": "anthropic", "model": "claude-sonnet-4-20250514", "in_tok": 2600, "out_tok": 750, "latency": 3600},
            {"agent": "writer", "provider": "anthropic", "model": "claude-sonnet-4-20250514", "in_tok": 3500, "out_tok": 1200, "latency": 5400},
            {"agent": "critic", "provider": "anthropic", "model": "claude-sonnet-4-20250514", "in_tok": 2200, "out_tok": 120, "latency": 1500},
        ],
    },
    {
        "query": "What are the environmental and economic impacts of large-scale solar farm deployment in desert regions?",
        "status": "complete",
        "sub_tasks": [
            "What is the current LCOE for utility-scale desert solar?",
            "How do desert solar farms affect local ecosystems?",
            "What are the water usage implications of solar panel cleaning in arid regions?",
            "Which desert solar megaprojects are operational or under construction?",
        ],
        "analysis": "Desert solar deployment offers exceptional capacity factors (25-35%) and declining costs, but ecological impacts on fragile desert ecosystems require careful site selection. Water-free cleaning technologies and elevated panel designs are mitigating the most significant environmental concerns.",
        "report": "# Desert Solar Deployment: Impact Assessment\n\n## Executive Summary\nLarge-scale desert solar is among the most cost-effective renewable energy sources, but requires ecological stewardship.\n\n## Key Findings\n- Desert solar LCOE has dropped below $20/MWh in optimal locations\n- Habitat fragmentation is the primary ecological concern\n- Robotic dry-cleaning reduces water usage by 90%\n- NEOM and Noor-Ouarzazate represent leading megaprojects\n\n## Conclusion\nDesert solar is economically compelling and environmentally manageable with modern mitigation strategies.",
        "iterations": 1,
        "duration_seconds": 38.1,
        "traces": [
            {"agent": "planner", "provider": "openai", "model": "gpt-4o-mini", "in_tok": 300, "out_tok": 200, "latency": 1100},
            {"agent": "researcher", "provider": "openai", "model": "gpt-4o-mini", "in_tok": 2800, "out_tok": 2000, "latency": 14200},
            {"agent": "analyst", "provider": "anthropic", "model": "claude-sonnet-4-20250514", "in_tok": 3500, "out_tok": 850, "latency": 3900},
            {"agent": "writer", "provider": "anthropic", "model": "claude-sonnet-4-20250514", "in_tok": 4200, "out_tok": 1400, "latency": 6100},
            {"agent": "critic", "provider": "anthropic", "model": "claude-sonnet-4-20250514", "in_tok": 2500, "out_tok": 130, "latency": 1600},
        ],
    },
    {
        "query": "How is AI being used to accelerate drug discovery and what are the current limitations?",
        "status": "failed",
        "sub_tasks": [],
        "analysis": "",
        "report": "",
        "iterations": 0,
        "duration_seconds": 5.2,
        "traces": [
            {"agent": "planner", "provider": "openai", "model": "gpt-4o-mini", "in_tok": 250, "out_tok": 60, "latency": 800},
        ],
    },
]


def calc_cost(model, in_tok, out_tok):
    rates = {
        "gpt-4o-mini": {"input": 0.15, "output": 0.60},
        "claude-sonnet-4-20250514": {"input": 3.00, "output": 15.00},
    }
    r = rates.get(model, {"input": 1.0, "output": 3.0})
    return (in_tok * r["input"] + out_tok * r["output"]) / 1_000_000


async def seed():
    await init_db()

    async with async_session() as session:
        existing = (await session.execute(
            ResearchRun.__table__.select()
        )).fetchall()
        if existing:
            print(f"Database already has {len(existing)} runs. Skipping seed.")
            return

    base_time = datetime.utcnow() - timedelta(hours=24)

    async with async_session() as session:
        for i, demo in enumerate(DEMO_RUNS):
            run_id = str(uuid.uuid4())
            created = base_time + timedelta(hours=i * 3)

            total_in = sum(t["in_tok"] for t in demo["traces"])
            total_out = sum(t["out_tok"] for t in demo["traces"])
            total_cost = sum(calc_cost(t["model"], t["in_tok"], t["out_tok"]) for t in demo["traces"])

            run = ResearchRun(
                id=run_id,
                query=demo["query"],
                status=demo["status"],
                report=demo["report"] or None,
                sub_tasks=json.dumps(demo["sub_tasks"]),
                research_findings=json.dumps([]),
                analysis=demo["analysis"] or None,
                critic_feedback="" if demo["status"] == "complete" else None,
                iterations=demo["iterations"],
                total_input_tokens=total_in,
                total_output_tokens=total_out,
                estimated_cost_usd=round(total_cost, 6),
                created_at=created,
                completed_at=created + timedelta(seconds=demo["duration_seconds"]) if demo["status"] == "complete" else None,
                duration_seconds=demo["duration_seconds"],
            )
            session.add(run)

            trace_time = created
            for t in demo["traces"]:
                trace = AgentTrace(
                    id=str(uuid.uuid4()),
                    run_id=run_id,
                    agent_name=t["agent"],
                    input_tokens=t["in_tok"],
                    output_tokens=t["out_tok"],
                    latency_ms=t["latency"],
                    llm_provider=t["provider"],
                    llm_model=t["model"],
                    output_preview=f"[{t['agent']}] processed successfully",
                    timestamp=trace_time,
                )
                session.add(trace)
                trace_time += timedelta(milliseconds=t["latency"])

        await session.commit()

    print(f"Seeded {len(DEMO_RUNS)} demo research runs.")


if __name__ == "__main__":
    asyncio.run(seed())
