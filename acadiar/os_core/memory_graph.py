from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from threading import RLock
from typing import Any, Iterable


@dataclass(frozen=True)
class MemoryRecord:
    id: str
    layer: str
    text: str
    metadata: dict[str, Any]
    created_at: str
    embedding: tuple[float, ...]

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data['embedding'] = list(self.embedding)
        return data


class MemoryView:
    """Compatibility view over one MemoryGraph, never a separate store."""

    def __init__(self, graph: 'MemoryGraph', layer: str | None = None) -> None:
        self.graph = graph
        self.layer = layer

    def add(self, text: str, **metadata: Any) -> MemoryRecord:
        return self.graph.add(text, layer=self.layer or metadata.pop('layer', 'persistent'), metadata=metadata)

    def search(self, query: str, *, top_k: int = 5) -> list[MemoryRecord]:
        return self.graph.search(query, top_k=top_k, layer=self.layer)

    def all(self) -> list[MemoryRecord]:
        return self.graph.records(layer=self.layer)


class MemoryGraph:
    """Unified Memory Graph: episodic, semantic, persistent, and working-set views.

    This is the single source of truth. Former vector/conversation/longterm/
    episodic memory paths become MemoryView instances over this graph.
    """

    LAYERS = {'episodic', 'semantic', 'persistent', 'working_set'}

    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path) if path else None
        self._records: dict[str, MemoryRecord] = {}
        self._layer_index: dict[str, set[str]] = {layer: set() for layer in self.LAYERS}
        self._query_cache: dict[str, list[str]] = {}
        self._lock = RLock()
        if self.path and self.path.exists():
            self._load()
        self.episodic_memory = MemoryView(self, 'episodic')
        self.vector_memory = MemoryView(self, 'semantic')
        self.longterm_memory = MemoryView(self, 'persistent')
        self.conversation_memory = MemoryView(self, 'working_set')

    @staticmethod
    def embed(text: str, dims: int = 32) -> tuple[float, ...]:
        # Deterministic hashed bag-of-tokens. Replaces repeated embedding calls with cacheable vectors.
        vec = [0.0] * dims
        for raw in text.lower().replace('\n', ' ').split():
            token = raw.strip(".,:;!?()[]{}<>\"'")
            if not token:
                continue
            h = int(hashlib.sha256(token.encode('utf-8')).hexdigest(), 16)
            vec[h % dims] += 1.0
        norm = sum(v * v for v in vec) ** 0.5 or 1.0
        return tuple(v / norm for v in vec)

    def add(self, text: str, *, layer: str = 'persistent', metadata: dict[str, Any] | None = None) -> MemoryRecord:
        if layer not in self.LAYERS:
            raise ValueError(f'unknown memory layer: {layer}')
        created_at = datetime.now(timezone.utc).isoformat()
        rid = hashlib.sha256(f'{layer}:{text}:{created_at}'.encode('utf-8')).hexdigest()[:24]
        record = MemoryRecord(id=rid, layer=layer, text=text, metadata=metadata or {}, created_at=created_at, embedding=self.embed(text))
        with self._lock:
            self._records[rid] = record
            self._layer_index[layer].add(rid)
            self._query_cache.clear()
        return record

    def ingest_batch(self, events: Iterable[dict[str, Any]]) -> int:
        count = 0
        for event in events:
            text = str(event.get('text') or event.get('message') or event.get('payload') or '')
            if text:
                self.add(text, layer=str(event.get('layer', 'episodic')), metadata={k: v for k, v in event.items() if k not in {'text', 'message', 'payload', 'layer'}})
                count += 1
        if self.path:
            self.save()
        return count

    def records(self, *, layer: str | None = None) -> list[MemoryRecord]:
        with self._lock:
            if layer is None:
                return list(self._records.values())
            return [self._records[i] for i in self._layer_index.get(layer, set())]

    def search(self, query: str, *, top_k: int = 5, layer: str | None = None) -> list[MemoryRecord]:
        key = hashlib.sha256(f'{layer}:{top_k}:{query}'.encode('utf-8')).hexdigest()
        with self._lock:
            if key in self._query_cache:
                return [self._records[i] for i in self._query_cache[key] if i in self._records]
        q = self.embed(query)
        candidates = self.records(layer=layer)
        scored = sorted(((self._cosine(q, r.embedding), r.created_at, r) for r in candidates), key=lambda x: (x[0], x[1]), reverse=True)
        picked = [r for score, _, r in scored[:top_k] if score > 0]
        with self._lock:
            self._query_cache[key] = [r.id for r in picked]
        return picked

    def save(self) -> None:
        if not self.path:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps([r.to_dict() for r in self.records()], indent=2, sort_keys=True), encoding='utf-8')

    def _load(self) -> None:
        data = json.loads(self.path.read_text(encoding='utf-8'))
        for item in data:
            r = MemoryRecord(id=item['id'], layer=item['layer'], text=item['text'], metadata=item.get('metadata', {}), created_at=item['created_at'], embedding=tuple(float(x) for x in item.get('embedding', [])))
            self._records[r.id] = r
            self._layer_index.setdefault(r.layer, set()).add(r.id)

    @staticmethod
    def _cosine(a: tuple[float, ...], b: tuple[float, ...]) -> float:
        return sum(x * y for x, y in zip(a, b))
