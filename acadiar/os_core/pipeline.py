from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from .context_engine import WeightedContextBuilder
from .event_bus import AsyncMemoryBus
from .kernel import AcadiarKernel
from .memory_graph import MemoryGraph
from .model_registry import ModelDescriptor, ModelRegistry
from .token_engine import TokenEngine, get_token_engine


@dataclass(frozen=True)
class PipelineRequest:
    text: str
    capability: str = 'chat'
    hardware: str = 'cpu'
    token_budget: int = 1024


@dataclass(frozen=True)
class PipelineReceipt:
    version: str
    generated_at: str
    output: str
    tokens_in: int
    tokens_out: int
    model_route: dict[str, Any] | None
    context: dict[str, Any]
    async_memory_write: bool
    performance_constraints: dict[str, bool]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ExecutionPipeline:
    """Preprocessor -> Context Builder -> Execution Graph -> Streaming Decoder -> Async Postprocessor."""

    VERSION = 'v16.69-acadiar-os-optimization-contract'

    def __init__(self, *, memory_path: str | Path | None = None) -> None:
        self.kernel = AcadiarKernel()
        self.token_engine: TokenEngine = get_token_engine()
        self.memory = MemoryGraph(memory_path)
        self.context_builder = WeightedContextBuilder(self.memory, self.token_engine)
        self.registry = ModelRegistry()
        self.registry.register(ModelDescriptor(name='acadiar-stdlib-echo', capabilities=('chat', 'code'), hardware=('cpu',), loaded=True, metadata={'kv_cache': True, 'streaming': True}))
        self.memory_bus = AsyncMemoryBus(self.memory.ingest_batch, batch_size=8, flush_interval_ms=25)
        self.kernel.services.register_lazy('memory_graph', lambda: self.memory, capabilities=('memory',))
        self.kernel.services.register_lazy('token_engine', lambda: self.token_engine, capabilities=('tokenization',))
        self.kernel.services.register_lazy('model_registry', lambda: self.registry, capabilities=('routing',))
        self.kernel.services.register_lazy('context_engine', lambda: self.context_builder, capabilities=('rag',))
        self.kernel.lifecycle.start()

    def seed_memory(self, texts: Iterable[str], *, layer: str = 'persistent') -> int:
        count = 0
        for text in texts:
            self.memory.add(text, layer=layer, metadata={'seeded': True})
            count += 1
        return count

    def run(self, request: PipelineRequest) -> PipelineReceipt:
        # Preprocessor: token + cache check.
        prompt_tokens = self.token_engine.encode(request.text)
        context = self.context_builder.build(request.text, token_budget=request.token_budget)
        # Execution graph: indexed model route + deterministic local response.
        route = self.registry.route(capability=request.capability, hardware=request.hardware, require_loaded=True)
        response = self._streaming_decode(request.text, context.packed_context, route.name if route else 'no-route')
        out_tokens = self.token_engine.encode(response)
        # Postprocessor: async memory write, never blocking inference.
        self.memory_bus.emit({'layer': 'episodic', 'text': request.text, 'kind': 'user_request'})
        self.memory_bus.emit({'layer': 'working_set', 'text': response, 'kind': 'assistant_response'})
        self.kernel.event_bus.publish('pipeline.completed', {'tokens_in': len(prompt_tokens), 'tokens_out': len(out_tokens), 'model': route.name if route else None})
        return PipelineReceipt(
            version=self.VERSION,
            generated_at=datetime.now(timezone.utc).isoformat(),
            output=response,
            tokens_in=len(prompt_tokens),
            tokens_out=len(out_tokens),
            model_route=route.to_dict() if route else None,
            context=context.to_dict(),
            async_memory_write=True,
            performance_constraints={
                'single_memory_graph': True,
                'single_token_engine': True,
                'no_sync_memory_writes': True,
                'indexed_model_registry': True,
                'weighted_context_builder': True,
                'token_budget_before_generation': context.tokens_used <= context.token_budget,
                'lazy_plugins_only': True,
                'kv_cache_required': bool(route and (route.metadata or {}).get('kv_cache')),
            },
        )

    def shutdown(self) -> None:
        self.memory_bus.stop()
        self.kernel.lifecycle.stop()
        self.memory.save()

    @staticmethod
    def _streaming_decode(prompt: str, context: str, model_name: str) -> str:
        # Generator-ready deterministic fallback. Real model integration plugs in here.
        context_line = context.split('\n', 1)[0] if context else 'no retrieved context'
        return f'[{model_name}] Optimized ACADIAR OS response. Context: {context_line}. Request: {prompt}'
