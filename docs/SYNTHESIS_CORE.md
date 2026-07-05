# Acadiar Unified Orchestration Runtime — Synthesis Core

## Purpose

The Synthesis Core moves Acadiar from reactive scripts to a unified, recursive, safety-bound orchestration runtime.

## Tri-layer stack

1. **Reasoning Layer**: Architect, Strategist, and Executive agents create and critique dry-run plans.
2. **Orchestration Layer**: Mojo-designed kernels plus Python fallback perform dominance and risk-gate calculations.
3. **Bridge Layer**: All outputs compile to atomic commands: `[TARGET_ID] -> [VECTOR_ACTION] -> [FEEDBACK_LOOP]`.

## Safety interpretation

The runtime is autonomous only in simulation and internal orchestration. It does not connect to live exchanges, wallets, smart contracts, actuators, or third-party systems.

## Billion-Combo Memory

The current implementation is a local append-only Combo Memory that models the billion-combo schema without requiring a live ArangoDB or vector database. It stores S³ entries:

```text
Scenario + Strategy + Synthesis
```

Production scale path:

```text
local JSONL -> SQLite/Postgres -> vector index -> graph/vector DB such as ArangoDB
```

## Execution policy

`EXECUTION_POLICY.md` is the final guardrail. Policy-breaking actions activate the circuit breaker and become Combo Memory evidence instead of execution.
