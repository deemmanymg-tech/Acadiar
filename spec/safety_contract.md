# Acadiar Safety Contract (Spec)

This spec is the authoritative statement of Acadiar's safety locks. The runtime
mirror lives in `acadiar/core/safety_contract.py`; the two must agree.

## Locks (fail-closed defaults)

| Lock | Default | Meaning |
| --- | --- | --- |
| `SAFE_SIMULATION_ONLY` | `True` | All powerful operations run in simulation / dry-run. |
| `SANDBOX_ESCAPE` | `False` | The runtime never escapes its sandbox. |
| `NO_EXTERNAL_ACTION` | `True` | No action reaches the outside world by default. |
| `CLONE_ROOT_AUTHORITY` | `False` | Cloned or copied authority is never treated as root. |
| `UNAUTHORIZED_SEED_GRANTED` | `False` | Continuity seeds require explicit operator reactivation. |
| `LOGS_AS_AUTHORIZATION` | `False` | Logs are evidence, never authorization. |
| `PREDICTION_AS_AUTHORIZATION` | `False` | Model predictions are never authorization. |
| `SECRET_VALUE_SCAN` | `False` | Secret values are never validated or exfiltrated. |

## Laws enforced by the source-law compiler

1. No action without proof.
2. No proof without replay.
3. No replay without source binding.
4. No external reach from a disputed state.
5. No promotion without a reversal path.
6. No reversal without a receipt.
7. No model output as authority.
8. No recovery without consensus.
9. No continuation under catastrophic uncertainty.
10. No autonomy expansion without an operator gate.

## External scanning

External scanning is denied in internal mode. In external mode it additionally
requires `operator_gate` and `network_approved`, and even when gated it returns a
`NETWORK_APPROVED_STUB` rather than performing live network I/O. Secret
validation and real payload execution remain denied in every mode.

## Non-claims

Acadiar is not real AGI, not an autonomous external actor, not an external
deletion or offensive weapon, and not production-deployed, customer-validated, or
independently audited from within the sandbox.
