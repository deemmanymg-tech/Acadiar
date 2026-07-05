from __future__ import annotations

from dataclasses import dataclass, asdict
import hashlib
from typing import Any

from .memory_graph import MemoryGraph, MemoryRecord
from .token_engine import TokenEngine, get_token_engine


@dataclass(frozen=True)
class ContextItem:
    record_id: str
    layer: str
    text: str
    score: float
    token_count: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ContextPacket:
    query: str
    packed_context: str
    token_budget: int
    tokens_used: int
    items: list[dict[str, Any]]
    cache_hit: bool

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class WeightedContextBuilder:
    """Vectorized RAG pipeline: search, normalize, compress, budget, pack."""

    def __init__(self, memory: MemoryGraph, token_engine: TokenEngine | None = None) -> None:
        self.memory = memory
        self.token_engine = token_engine or get_token_engine()
        self._cache: dict[str, ContextPacket] = {}

    def build(self, query: str, *, top_k: int = 8, token_budget: int = 1024) -> ContextPacket:
        key = hashlib.sha256(f'{query}:{top_k}:{token_budget}'.encode('utf-8')).hexdigest()
        if key in self._cache:
            pkt = self._cache[key]
            return ContextPacket(query=pkt.query, packed_context=pkt.packed_context, token_budget=pkt.token_budget, tokens_used=pkt.tokens_used, items=pkt.items, cache_hit=True)
        results = self.memory.search(query, top_k=top_k)
        q = self.memory.embed(query)
        raw: list[tuple[float, MemoryRecord]] = [(self.memory._cosine(q, r.embedding), r) for r in results]
        max_score = max([s for s, _ in raw], default=1.0) or 1.0
        seen: set[str] = set()
        items: list[ContextItem] = []
        for score, record in sorted(raw, key=lambda x: x[0], reverse=True):
            compressed = ' '.join(record.text.split())
            fingerprint = hashlib.sha256(compressed.lower().encode('utf-8')).hexdigest()
            if fingerprint in seen:
                continue
            seen.add(fingerprint)
            norm = score / max_score
            items.append(ContextItem(record_id=record.id, layer=record.layer, text=compressed, score=round(norm, 4), token_count=len(self.token_engine.encode(compressed))))
        packed, used = self.token_engine.pack_to_budget([f'[{i.layer}:{i.score}] {i.text}' for i in items], token_budget)
        pkt = ContextPacket(query=query, packed_context=packed, token_budget=token_budget, tokens_used=used, items=[i.to_dict() for i in items], cache_hit=False)
        self._cache[key] = pkt
        return pkt
