# Titan Call Defensive Guardian Swarm

ACADIAR now includes a safe fictional ability inspired by the idea of calling nearby titans.

It does **not** call units to fight. It calls ACADIAR guardian subsystems into a defensive coordination mesh.

## Implemented ability

```plain text
titan_call_defensive_guardian_swarm
```

## Safe modes

```plain text
defensive_ring
rescue_corridor
evacuation_shield
diagnostic_swarm
training_sim
lockdown
```

## Safe abilities

- call nearby ACADIAR guardian subsystems;
- coordinate defensive ring simulation;
- create evacuation/rescue corridor plan;
- activate privacy and evidence receipts;
- escalate to lockdown if fight/weapon/pursuit intent appears;
- run training scenario without real-world force.

## Blocked

- calling units to fight or attack;
- pursuit or retaliation;
- restraint/incapacitation;
- weaponized swarm behavior;
- autonomous use of force;
- surveillance targeting;
- real-world command of drones, robots, people, or devices.

## Commands

```bash
python -m acadiar titan-call --demo
python -m acadiar titan-call --fight
python -m acadiar titan-call --mode rescue_corridor
python -m acadiar chat "titan call"
```
