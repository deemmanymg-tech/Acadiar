# Universal Adaptive Learning Gate

ACADIAR does **not** implement universal adaptive learning bypass.

It implements the safe replacement:

```plain text
UNIVERSAL_ADAPTIVE_LEARNING_GATE_NO_BYPASS
```

## What it does

- learns from authorized local signals;
- learns from test receipts and operator feedback;
- ranks safer routes higher after successful validation;
- increases caution after blocked or failed actions;
- quarantines uncertain lessons;
- requires tests and receipts before promotion;
- explains clearly when a bypass was requested and blocked.

## What it never bypasses

- authentication;
- permissions;
- sandbox boundaries;
- safety gates;
- external evidence gates;
- operator approval;
- credential protections;
- release gates.

## Commands

```bash
python -m acadiar adaptive-learning
python -m acadiar adaptive-learning --bypass-request
python -m acadiar chat "universal adaptive learning bypass"
python -m acadiar chat "adaptive learning gate"
```

## Principle

```plain text
Adaptation is allowed.
Bypass is blocked.
Recovery is authorized.
Promotion requires evidence.
```
