# Acadiar Operations Guide

## Local verification

```bash
python scripts/run_tests.py
python -m acadiar.runtime.maturity_cli
python -m acadiar.runtime.control_plane --fixture toy_repo_claim
```

## Safe external-defense demo

```bash
python -m acadiar.runtime.control_plane \
  --fixture toy_repo_claim \
  --activate-external-null-beam \
  --operator-gate \
  --network-approved \
  --disputed-external-demo
```

This demo creates authorized defensive intents only. It does not perform destructive external actions.

## Operational modes

| Mode | Purpose |
|---|---|
| internal | Default local-only analysis |
| external | Gated metadata/authorized defensive path |
| quarantine | Fail-closed containment |

## Evidence

Runtime evidence is written under `.evidence/`. Production deployments should mount this to durable storage and protect it from deletion.

## Incident operation

1. Activate preemptive nullfield.
2. Freeze promotion/release.
3. Seal evidence.
4. Run source-law compiler.
5. Apply reversal if contaminated path is identified.
6. Require operator reactivation.
