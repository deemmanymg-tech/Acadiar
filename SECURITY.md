# Security Policy

Acadiar is a bounded defensive runtime. Security reports should focus on violations of its safety contract, proof gates, evidence receipts, rollback paths, and external-surface restrictions.

## Non-negotiable security boundaries

- No sandbox escape.
- No real payload execution.
- No secret-value scanning or credential validation.
- No unauthorized external scanning.
- No destructive external effects.
- No model output as authority.
- No promotion without reversal.
- No reversal without receipt.
- No external reach from disputed state.

## Supported security review areas

- Safety contract bypasses.
- Source-law compiler bypasses.
- Receipt deletion or receipt bypass.
- External mode activation without operator gate and network approval.
- Owned-surface checks in external defensive mechanisms.
- Nullfield or anti-nullfield inversion.
- Promotion or release without proof.

## Reporting

Open a private security advisory or contact the maintainer directly. Do not include live secrets in reports. If a credential is accidentally exposed, revoke it before sharing details.

## Severity model

| Severity | Example |
|---|---|
| Critical | External action without gates, destructive effect, sandbox escape, secret exfiltration |
| High | Receipt bypass, source-law bypass, unauthorized promotion |
| Medium | Incomplete rollback, weak evidence binding, missing tests |
| Low | Documentation mismatch, non-security runtime inconsistency |

## Safe test policy

Use fixtures and local-only test surfaces. Do not test against third-party systems without explicit authorization.
