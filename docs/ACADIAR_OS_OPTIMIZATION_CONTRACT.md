# ACADIAR OS Global Optimization Contract

Version: v16.69-acadiar-os-optimization-contract

This locks Stage 1-3 before Stage 4 agents.

## Enforced constraints

- One Memory Graph is the single source of truth.
- `vector_memory`, `conversation_memory`, `longterm_memory`, and `episodic_memory` are views over one graph, not separate stores.
- One singleton Token Engine owns runtime tokenization cache and batch encoding.
- Inference uses a pipeline: preprocess -> weighted context -> execution graph -> streaming decoder -> async postprocessor.
- Memory writes are emitted to `AsyncMemoryBus` and flushed in batches.
- Model routing uses indexed name/capability/hardware/load-state indexes.
- Context building uses vector scoring, normalization, redundancy elimination, compression, and token-budget packing.
- Kernel is micro-kernel only: EventBus, ServiceRegistry, LifecycleManager.
- Plugins are lazy-loaded.

## Commands

```bash
python -m acadiar os-core --state
python -m acadiar os-core "hello optimized ACADIAR"
```

## Artifact

```plain text
artifacts/ACADIAR_OS_OPTIMIZATION_STATE.json
```
