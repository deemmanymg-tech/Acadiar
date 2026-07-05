# Mini-Lab Evolutionary Engine

`acadiar/mini_lab/evolutionary_engine.py` adds `SupernovaEvolutionaryEngine`.

It converts failed Mini-Lab gates into operator evidence-collection tasks.

## Boundary

The engine can generate tasks automatically. It cannot close E07-E11 by itself.

- E07 needs real provider credentials and live model-call logs.
- E08 needs real deployment validation and rollback evidence.
- E09 needs independent security review.
- E10 needs legal/privacy signoff.
- E11 needs real customer pilot telemetry and E01-E10 closed.

## Command

```bash
python -m acadiar mini-lab evolution-path
```

Output artifact:

```plain text
artifacts/mini_lab_evolution_path.json
```
