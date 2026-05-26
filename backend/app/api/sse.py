import asyncio
import json

from fastapi import APIRouter
from sse_starlette.sse import EventSourceResponse

from app.services.event_bus import event_bus

sse_router = APIRouter()


@sse_router.get("/research/{run_id}/stream")
async def stream_run(run_id: str):
    queue = event_bus.subscribe(run_id)

    async def event_generator():
        try:
            while True:
                event = await asyncio.wait_for(queue.get(), timeout=300)
                yield {
                    "event": event["event"],
                    "data": json.dumps(event["data"]),
                }
                if event["event"] in ("run_complete", "run_failed"):
                    break
        except asyncio.TimeoutError:
            yield {"event": "timeout", "data": json.dumps({"message": "Stream timed out"})}
        finally:
            event_bus.unsubscribe(run_id, queue)

    return EventSourceResponse(event_generator())
