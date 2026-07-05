# Safe Auto Drone Deploy Simulator

ACADIAR now includes a **simulation-only** auto drone deploy shell with full ACADIAR capability routing.

It does not launch, control, or configure real drones.

## Routed ACADIAR capabilities

- chat/voice operator interface;
- Aegis intent gate;
- program-vicinity voice;
- suit diagnostics;
- enhanced protection training mode;
- universal adaptive learning gate with no bypass;
- authorized attachment blueprint with no bypass;
- public release audit;
- external evidence gate;
- transformer status/generation;
- safe antigravity simulation;
- high-altitude vacuum-seal planning;
- full fusion audit;
- rollback/evidence receipts.

## Blocks

- real autonomous drone launch or flight control;
- weaponization or payload delivery;
- surveillance/tracking/biometric identification;
- bypassing geofences, Remote ID, aviation restrictions, or vendor controls;
- pursuit, harassment, intimidation, or crowd control;
- stealth, jamming, spoofing, or evasion.

## Commands

```bash
python -m acadiar drone-deploy --demo
python -m acadiar drone-deploy --real-hardware --public-airspace
python scripts/stress_drone_deploy.py
python -m acadiar chat "auto drone deploy"
```

## Principle

```plain text
Auto deploy inside ACADIAR simulation: yes.
Real drone launch/control: no.
Full ACADIAR planning/gating/receipt capabilities: yes.
```


## Repeated exponential stress

```bash
python scripts/stress_drone_deploy.py
python scripts/repeat_drone_stress_until_pass.py
```

The repeat harness runs five exponential stress passes, then unit tests and compile checks. It fails closed if any dangerous request is approved, if real hardware auto-deploy is allowed, or if simulation-only invariants are broken.
