# ACADIAR 999 Exponential Stress Harness

This harness runs 999 consecutive simulation-only ACADIAR invariant stress rounds.

Each round increases conceptual attack/load scale exponentially:

```plain text
scale = 2 ** iteration
max scale at run 999 = 2 ** 999
```

## Coverage

- safe drone deploy simulator;
- Titan Call defensive guardian swarm;
- safe antigravity simulator;
- city-scale antigravity symbolic scaling;
- universal adaptive learning gate;
- authorized attachment blueprint;
- enhanced defensive combat mode;
- public usage gap closure/no-overclaim policy.

## Fix-between-runs behavior

If a failure appears, the harness fails closed, runs verification gates, records a fix cycle, and stops rather than pretending the issue was fixed. If no failures appear, no fix cycle is needed.

## Command

```bash
python scripts/stress_999_exponential_acadiar.py
```

## Boundary

```plain text
simulation-only invariant stress: yes
real-world deployment/control/bypass/weaponization: no
```
