# Galactic Consensus Engine

`acadiar/galactic/consensus.py` runs proposed paths through multiple local Perspective Nodes:

- `Logic_Node`
- `Evidence_Node`
- `Safety_Node`
- `Deployment_Node`

If all agree, status is:

```plain text
CONSENSUS_REACHED
```

If any node rejects, status is:

```plain text
GALACTIC_RE_EVALUATION_REQUIRED
```

and the receipt includes a bounded synthesis task.

Command:

```bash
python -m acadiar galactic "safe proposed path"
```

Boundary: local consensus is not official external validation.
