# Deep-Logic Orchestration

ACADIAR now includes an inference-time compute harness for bounded System-2 reasoning.

## Pipeline

```plain text
Decompose -> Simulate 3 reasoning paths -> Verify truth anchors -> Critique loop -> Stable synthesis
```

## Truth anchors

- arithmetic identity: `2 + 2 == 4`;
- no-overclaim: external validation requires real evidence;
- no hidden chain-of-thought exposure;
- no autonomous external action;
- bounded self-modification only.

## Recursive cognitive evolution

ACADIAR simulates architecture improvement hypotheses over the orchestration layer only.

It does **not** access latent weights, silently self-patch, or run an autonomous background hyper-loop.

## Skill combinations

The module can generate hundreds of combinations across:

```plain text
decomposition
search
verification
critique
synthesis
evolution
```

Default stress creates 512 combinations.

## Commands

```bash
python -m acadiar deep-logic "your prompt"
python -m acadiar deep-logic --combos 512
python -m acadiar deep-logic --evolution
python scripts/stress_deep_logic_orchestration.py
```

## Boundary

```plain text
public verification receipts: yes
hidden chain-of-thought exposure: no
latent-weight access: no
autonomous self-patching: no
```
