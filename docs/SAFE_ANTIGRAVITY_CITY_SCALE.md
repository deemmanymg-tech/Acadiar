# Safe City-Scale Antigravity Simulation

ACADIAR now supports a fictional exponential power/range/depth scale keyed to a New York City building-count reference.

Default reference:

```plain text
New York City building-count reference = 1,000,000
```

This is a configurable round reference value for simulation. Replace it with a verified NYC DOB/Open Data count if exact official counting is required.

## Scaling

```plain text
power multiplier expression = 2 ** building_count
range multiplier expression = 2 ** (building_count / 1000)
depth multiplier expression = 2 ** (building_count / 10000)
```

The code reports log/display multipliers instead of computing impossible huge integers.

## Commands

```bash
python -m acadiar antigravity --nyc-scale
python -m acadiar antigravity --nyc-scale --building-count 1000000
python -m acadiar chat "nyc antigravity scale"
```

## Boundary

```plain text
Fictional/game/UI simulation: yes
Real force generation: no
Weaponized antigravity: blocked
Real NYC-wide hardware effect: no
```
