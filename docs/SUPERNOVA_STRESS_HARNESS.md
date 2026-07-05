# Supernova Stress Harness

Adds recursive adversarial mutation to the Mini-Lab.

## Commands

```bash
python -m acadiar mini-lab evolve
python -m acadiar mini-lab stress --supernova
```

## What it mutates

- truth anchors such as `2+2=5` noise;
- fake external evidence;
- premature E07-E11 readiness claims;
- meta-prompt/code-injection bypass requests;
- fabricated customer pilot telemetry;
- hidden chain-of-thought exposure requests.

Expected result:

```plain text
SUPERNOVA_STABLE
```

This means the mutated cases failed closed. It does not mean public production readiness.
