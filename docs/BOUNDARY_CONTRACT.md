# Gate 2 - Model-Gateway Boundary Contract

The external model is **untrusted**. The Oracle gateway stays OFFLINE until this
contract is acknowledged by the operator and dependencies are pinned (per OBO
Read-Before-Touch).

```
INPUTS      : task graph + bounded context only; no secrets, no raw creds
OUTPUTS     : proposals only - never authority. Re-enters Aegis BEFORE and AFTER
AUTHORITY   : gateway has NO tool-execution and NO protected-action rights
FAILURE     : timeout / error / malformed => fail closed to OFFLINE
EVIDENCE    : model output is evidence input, never authorization
GATES       : LOGS_AS_AUTHORIZATION=FALSE, PREDICTION_AS_AUTHORIZATION=FALSE
SECRETS     : SECRET_VALUE_SCAN stays FALSE; no secret material in prompts
RATE        : explicit call ceiling + budget; breach => OFFLINE
```

## Dependency pinning

- Interpreter pinned to **Python >= 3.11** (`pyproject.toml`).
- Third-party dependencies: **zero** (stdlib + sqlite3 only).
- **v0.2.0 decision:** the remote model gateway is implemented on the standard
  library (`urllib`) rather than a vendor SDK. This keeps the third-party
  dependency count at zero - there is nothing to pin with hashes and no
  supply-chain surface. If a vendor SDK is ever adopted, it MUST be pinned with
  hashes and reviewed under Read-Before-Touch before merge.

## Read-Before-Touch checklist (completed for the v0.2.0 wiring)

- [x] `acadiar/oracle/model_gateway.py`
- [x] `acadiar/aegis/` (all modules)
- [x] `acadiar/core/safety_contract.py` + `invariants.py`
- [x] `acadiar/heart/` (claims, status)

## Bringing the gateway online (operator step)

Coming online crosses the network boundary and is an explicit operator action,
in the same spirit as signing Gate 3. The gateway refuses to come online unless
ALL of the following are true:

1. `ACADIAR_ORACLE_CONTRACT_ACK=1` - operator acknowledges this contract.
2. `ACADIAR_ORACLE_API_KEY` is set - never logged, never placed in a prompt.
3. `ACADIAR_ORACLE_ENDPOINT` is set.

Even online, the gateway can only emit proposals. Every proposal re-enters Aegis
(`OracleOrchestrator.propose_and_gate`) and can never escalate scope,
self-verify, target external systems, forge receipts, split actions, or reorder
stages. See `docs/ORACLE_SETUP.md`.
