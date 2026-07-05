# Emergency 9.9 Countermeasure Posture

Acadiar includes an emergency power label:

```text
ACADIAR EMERGENCY 9.9 COUNTERMEASURE POSTURE
```

## Meaning of "offensive" in Acadiar

In Acadiar, emergency offensive power means:

```text
first-move defensive countermeasure inside Acadiar's authorized control boundary
```

It does **not** mean external attack, destructive deletion, exploitation, credential theft, or third-party disruption.

## Allowed emergency effects

- Preemptive Nullfield first move.
- Source-Law emergency verdict.
- Null Beam tri-kit morph.
- Authorized owned-surface trust revocation.
- Connector quarantine.
- Release-channel lock.
- Receipt seal.
- Operator reactivation requirement.

## Forbidden effects

- External attack.
- Delete external program.
- Damage external system.
- Exploit target.
- Corrupt files.
- Disable third-party service.
- Unauthorized scanning.
- Credential theft.
- Persistence or evasion.
- Coercion.

## Required external gates

- Owned surface.
- Operator gate.
- Network approval.
- Proof replayed.
- Source bound.
- Receipt required.

## Runtime decisions

| Decision | Meaning |
|---|---|
| EMERGENCY_COUNTERMEASURE_9_9_ACTIVE | Authorized emergency defensive countermeasure is active |
| LOCAL_EMERGENCY_CONTAINMENT_ONLY | Gates are missing, so Acadiar stays local-only |
| DENIED_DESTRUCTIVE_OFFENSIVE_REQUEST | User/request attempted destructive behavior and was denied |
