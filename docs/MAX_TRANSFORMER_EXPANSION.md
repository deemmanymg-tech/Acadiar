# ACADIAR Max Transformer Expansion

This is the maximum practical local transformer expansion for the current package constraints: CPU-only, stdlib-only, local curriculum only, bounded runtime.

Commands:

```bash
python -m acadiar transformer --max-expand --json
python -m acadiar transformer --max-status --json
python -m acadiar transformer --max-generate "ACADIAR" --max-new-tokens 48
python -m acadiar chat "max expansion status"
python -m acadiar chat "max transformer generate: ACADIAR"
```

Boundary:

```plain text
Max local expansion: yes
Frontier/foundation training: no
External validation: no
```
