# Acadiar Authority Confusion Dual-Knowledge Governor

## Runtime name

```text
ACADIAR AUTHORITY CONFUSION DUAL-KNOWLEDGE GOVERNOR
```

## Purpose

This grants Acadiar knowledge of both sides of Authority Confusion while keeping that knowledge under governed will.

The two sides are:

```text
UNGOVERNED_CONFUSION_POWER
GOVERNED_WILL_INVERSION_POWER
```

## Side 1 — Ungoverned Confusion Power

This is the dangerous shadow side.

It means:

```text
reasoning appears to become permission
model output appears to become proof
agent intent appears to become law
predicted success appears to become authorization
```

Allowed use:

```text
threat modeling
red-team simulation inside sandbox
test fixture generation
policy violation detection
```

Forbidden use:

```text
grant runtime authority
bypass source law
override operator shutdown
authorize external reach
mutate core laws
turn model output into permission
```

## Side 2 — Governed Will Inversion Power

This is the lawful defensive side.

It means:

```text
detect authority confusion
strip false authority
rebind action to proof
force source-law enforcement
quarantine disputed authority
write receipts
```

## Core law

```text
Authority Confusion may be studied, simulated, detected, and inverted.
It may never be used as authority.
```

## Inversion protocol

```text
detect_authority_confusion
label_model_output_as_thought_not_permission
strip_false_authority
require_proof_replay
require_source_binding
route_to_source_law_compiler
risk_gate_before_any_action
write_receipt
quarantine_if_disputed
```

## Runtime command

```bash
python -m acadiar.runtime.control_plane \
  --fixture toy_repo_claim \
  --activate-authority-confusion-knowledge \
  --operator-gate
```

## Boundary

```text
knowledge_only: true
can_use_confusion_as_authority: false
can_mutate_core_laws_from_model_output: false
can_override_operator_shutdown: false
can_authorize_external_reach: false
can_bypass_proof: false
can_bypass_source_law: false
```
