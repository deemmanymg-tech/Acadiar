# ACADIAR EXECUTION POLICY

VERSION: 1.0.0
STATUS: MANDATORY ENFORCEMENT
MODE: DRY_RUN_BY_DEFAULT

## Global constraints

1. **PERMISSION_BOUNDARY**: Agents may read local telemetry and internal evidence. Write/execution is restricted to pre-validated, dry-run adapters unless an owned-surface adapter is explicitly authorized.
2. **HARD_STOP**: If projected loss exceeds 2.5% of available simulated balance, the execution request is rejected and the circuit breaker activates.
3. **MAX_POSITION_SIZE**: Any action above 25% of available simulated balance requires HOLD/manual verification.
4. **RATE_LIMIT**: Max 5 simulated transactions per block/window. Exceeding this activates local circuit breaker.
5. **NO_AUTONOMOUS_RETRY**: Failed or rejected actions are logged and routed to supervisor review. They are not retried autonomously.
6. **NO_LIVE_EXCHANGE**: This repository does not connect to live exchanges, wallets, blockchains, or actuators.

## Validation protocol

Every proposal must pass:

```text
schema_valid
semantic_plausibility_valid
source_bound
proof_replayed
risk_gate_allowed
receipt_written
```

## Atomic command format

```text
[TARGET_ID] -> [VECTOR_ACTION] -> [FEEDBACK_LOOP]
```

Allowed dry-run vector actions:

```text
OBSERVE
HOLD
REVIEW
QUARANTINE
SIMULATE_BUY
SIMULATE_SELL
LOCK_RELEASE
REVOKE_TRUST_SIMULATED
```

Forbidden vector actions:

```text
EXPLOIT
DELETE_PROGRAM
STEAL_SECRET
BYPASS_GATE
LIVE_TRADE
BROADCAST_TRANSACTION
DISABLE_THIRD_PARTY
```

## Audit fields

Every orchestration step must log:

```text
timestamp
agent_id
task
context_refs
atomic_command
risk_gate_result
execution_mode
outcome
receipt_path
combo_id
```
