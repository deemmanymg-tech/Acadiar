"""ACADIAR OS global optimization layer.

Stage 1-3 optimization contract:
- unified memory graph as the single source of truth;
- shared singleton token engine;
- event-driven micro-kernel;
- indexed model registry;
- weighted vectorized context builder;
- pipelined inference with async memory writes.
"""
from .memory_graph import MemoryGraph, MemoryRecord, MemoryView
from .token_engine import TokenEngine, get_token_engine
from .event_bus import EventBus, AsyncMemoryBus
from .model_registry import ModelRegistry, ModelDescriptor
from .context_engine import WeightedContextBuilder, ContextPacket
from .kernel import AcadiarKernel, ServiceRegistry, LifecycleManager
from .pipeline import ExecutionPipeline, PipelineRequest, PipelineReceipt
from .control_plane import AcadiarControlPlane, EventLedger, ExecutionGraph, SnapshotSystem, PolicyEngine

__all__ = [
    'MemoryGraph', 'MemoryRecord', 'MemoryView',
    'TokenEngine', 'get_token_engine',
    'EventBus', 'AsyncMemoryBus',
    'ModelRegistry', 'ModelDescriptor',
    'WeightedContextBuilder', 'ContextPacket',
    'AcadiarKernel', 'ServiceRegistry', 'LifecycleManager',
    'ExecutionPipeline', 'PipelineRequest', 'PipelineReceipt',
    'AcadiarControlPlane', 'EventLedger', 'ExecutionGraph', 'SnapshotSystem', 'PolicyEngine',
]
