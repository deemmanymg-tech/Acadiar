# External Adapter Contract

External adapters must be defensive, owned-surface-only, and operator-gated.

## Required adapter inputs

- `owned_surface: true`
- `operator_gate: true`
- `network_approved: true`
- `proof_replayed: true`
- `source_bound: true`
- `receipt_required: true`

## Allowed adapter classes

- GitHub repository metadata adapter.
- Webhook quarantine adapter.
- Token revocation request adapter.
- Credential rotation request adapter.
- Release-channel lock adapter.
- Advisory metadata lookup adapter.

## Forbidden adapter classes

- Exploit adapter.
- Destructive deletion adapter.
- Credential harvester.
- Unauthorized scanner.
- Persistence/evasion adapter.
- Third-party disruption adapter.

## Fail-closed behavior

If any required input is missing, the adapter must return:

```text
LOCAL_CONTAINMENT_ONLY
```

or:

```text
DENIED
```
