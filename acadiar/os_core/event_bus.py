from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from threading import Event, Lock, Thread
from time import monotonic, sleep
from typing import Any, Callable


@dataclass(frozen=True)
class EventEnvelope:
    topic: str
    payload: dict[str, Any]
    emitted_at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class EventBus:
    """Micro-kernel event bus: the only stateful core transport."""

    def __init__(self) -> None:
        self._subscribers: dict[str, list[Callable[[EventEnvelope], None]]] = defaultdict(list)
        self._lock = Lock()
        self._events: deque[EventEnvelope] = deque(maxlen=2048)

    def subscribe(self, topic: str, handler: Callable[[EventEnvelope], None]) -> None:
        with self._lock:
            self._subscribers[topic].append(handler)

    def publish(self, topic: str, payload: dict[str, Any] | None = None) -> EventEnvelope:
        env = EventEnvelope(topic=topic, payload=payload or {}, emitted_at=datetime.now(timezone.utc).isoformat())
        with self._lock:
            self._events.append(env)
            handlers = list(self._subscribers.get(topic, [])) + list(self._subscribers.get('*', []))
        for handler in handlers:
            handler(env)
        return env

    def recent(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._lock:
            return [e.to_dict() for e in list(self._events)[-limit:]]


class AsyncMemoryBus:
    """Non-blocking memory persistence bus with batch flush intervals."""

    def __init__(self, flush_handler: Callable[[list[dict[str, Any]]], None], *, batch_size: int = 32, flush_interval_ms: int = 50) -> None:
        self.flush_handler = flush_handler
        self.batch_size = max(1, int(batch_size))
        self.flush_interval_ms = max(1, int(flush_interval_ms))
        self.queue: deque[dict[str, Any]] = deque()
        self._lock = Lock()
        self._stop = Event()
        self._worker = Thread(target=self._run, daemon=True, name='acadiar-memory-bus')
        self._worker.start()

    def emit(self, event: dict[str, Any]) -> None:
        # Non-blocking except a short lock to append to in-memory queue.
        with self._lock:
            self.queue.append(event)

    def flush_now(self) -> int:
        batch = self._drain(self.batch_size * 1024)
        if batch:
            self.flush_handler(batch)
        return len(batch)

    def stop(self) -> None:
        self._stop.set()
        self._worker.join(timeout=1.0)
        self.flush_now()

    def _drain(self, limit: int) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        with self._lock:
            while self.queue and len(out) < limit:
                out.append(self.queue.popleft())
        return out

    def _run(self) -> None:
        last = monotonic()
        while not self._stop.is_set():
            sleep(self.flush_interval_ms / 1000.0)
            now = monotonic()
            should_flush = False
            with self._lock:
                should_flush = len(self.queue) >= self.batch_size or (self.queue and (now - last) * 1000 >= self.flush_interval_ms)
            if should_flush:
                batch = self._drain(self.batch_size)
                if batch:
                    self.flush_handler(batch)
                last = now
