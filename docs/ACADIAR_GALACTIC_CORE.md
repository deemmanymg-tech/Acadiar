# ACADIAR Galactic Core

The Mini-Lab now defaults to Galactic mode. `GalacticConsensusEngine` is the primary verification layer and `SynthesisNode` evidence harvesting is integrated into the E01-E11 contradiction path.

Commands:

```bash
python -m acadiar galactic --system-state
python -m acadiar mini-lab system-state
```

Output:

```plain text
artifacts/ACADIAR_SYSTEM_STATE.json
```

Cleanup is safe-prune only: generated legacy artifacts can be removed, but source code and active evidence slots are preserved.
