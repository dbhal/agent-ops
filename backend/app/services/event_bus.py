import asyncio
from collections import defaultdict


class EventBus:
    def __init__(self):
        self._subscribers: dict[str, list[asyncio.Queue]] = defaultdict(list)

    def subscribe(self, run_id: str) -> asyncio.Queue:
        queue = asyncio.Queue()
        self._subscribers[run_id].append(queue)
        return queue

    def unsubscribe(self, run_id: str, queue: asyncio.Queue):
        if run_id in self._subscribers:
            self._subscribers[run_id] = [q for q in self._subscribers[run_id] if q is not queue]
            if not self._subscribers[run_id]:
                del self._subscribers[run_id]

    async def emit(self, run_id: str, event_type: str, data: dict):
        for queue in self._subscribers.get(run_id, []):
            await queue.put({"event": event_type, "data": data})


event_bus = EventBus()
