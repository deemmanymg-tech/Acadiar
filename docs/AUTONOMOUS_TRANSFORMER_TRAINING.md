# ACADIAR Autonomous Transformer Training

ACADIAR now has a bounded autonomous training/expansion loop for its local tiny transformer.

What it does:

- builds a local curriculum from ACADIAR voice/docs;
- expands the scaffold from the seed tiny model to a larger toy config;
- trains the LM head with SGD on next-character prediction;
- writes a trained checkpoint and report;
- exposes status/generation via CLI and chat.

Commands:

```bash
python -m acadiar transformer --autotrain --json
python -m acadiar transformer --trained-status --json
python -m acadiar transformer --trained-generate "ACADIAR" --max-new-tokens 40
python -m acadiar chat "transformer train"
python -m acadiar chat "trained transformer generate: ACADIAR"
```

Boundary:

```plain text
Autonomous local training: yes
Autonomous expansion: yes
Full frontier/foundation training: no
External validation: no
```
