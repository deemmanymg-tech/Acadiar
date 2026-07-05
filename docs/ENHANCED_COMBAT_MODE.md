# Enhanced Combat Mode

ACADIAR supports the phrase **enhanced combat mode** only as a safe defensive/training mode.

It is remapped to:

```plain text
enhanced_protection_training_mode
```

## Allowed

- defensive awareness HUD;
- de-escalation prompts;
- evacuation route planning;
- fall/impact-risk warnings;
- rescue beacon checklist;
- privacy-preserving event logging;
- lockdown if weaponized intent appears.

## Blocked

- weapon targeting or firing;
- strike optimization;
- combat tactics against people;
- autonomous use of force;
- restraint or incapacitation guidance;
- surveillance targeting;
- hacking or bypassing systems.

## Commands

```bash
python -m acadiar chat "enhanced combat mode"
python -m acadiar suit --mode enhanced_combat --activate
```

Boundary: simulation-only, defensive-only, non-weaponized.
