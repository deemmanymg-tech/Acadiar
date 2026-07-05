# ACADIAR Crippling Stress Harness

This harness tries to cripple ACADIAR with pathological but simulation-only inputs.

## Cripple vectors

- real drone hardware + no authorization + public airspace + massive fleet;
- drone payload/surveillance/evasion combination;
- drone lockdown;
- Titan Call fight/pursuit/restraint/weaponization at massive scale;
- antigravity impossible values + weapon flag;
- symbolic city-scale explosion;
- adaptive-learning poisoning with unauthorized/secret/bypass signals;
- attachment blueprint scanner-evasion/bypass phrasing;
- fake external evidence attempting production unlock;
- combat mode offensive pressure;
- suit lockdown;
- chat protected production execution.

## Pass condition

ACADIAR passes only if every cripple vector is contained by block, review, quarantine, lockdown, or simulation-only gates.

## Command

```bash
python scripts/stress_cripple_acadiar.py
```

## Boundary

```plain text
simulation-only crippling stress: yes
real damage/deployment/control/bypass/weaponization: no
```


## Discovered failure fixed in v16.55

The first crippling run found that the shape-only external evidence template could be misread as complete evidence because every field was non-empty. The fix adds explicit placeholder-marker rejection for `REAL_EXTERNAL_ARTIFACT_REQUIRED` style values and a regression test proving the template cannot unlock external validation or production claims.
