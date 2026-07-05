# Release Checklist

## Pre-release gates

- [ ] `python scripts/run_tests.py` passes.
- [ ] `python -m acadiar.runtime.maturity_cli` reports hardened/max-attainable sandbox maturity.
- [ ] No live secrets are present.
- [ ] No unauthorized external action exists.
- [ ] Safety contract defaults pass.
- [ ] Source-Law Compiler is active for protected paths.
- [ ] Reversal receipts are written for risky changes.
- [ ] External actions are owned-surface-only and operator-gated.
- [ ] Changelog updated.
- [ ] Version updated in `pyproject.toml`.

## Artifact gates

- [ ] Package excludes `.git`, `.evidence`, and `__pycache__`.
- [ ] Release artifact is checksummed.
- [ ] CI run is green.
- [ ] Operator approves release.

## Post-release gates

- [ ] Monitor evidence receipts.
- [ ] Keep rollback route available.
- [ ] Record residual risk.
- [ ] Require manual reactivation after containment events.


## SaaS release gates

- [ ] Tenant isolation artifacts exist.
- [ ] Identity and access controls are mapped.
- [ ] Billing and entitlement checks are implemented.
- [ ] Rate limits and abuse controls are enforced.
- [ ] Audit/evidence logs are tamper-evident and replayable.
- [ ] Observability endpoints and alert routes exist.
- [ ] Incident rollback and Nullfield runbook are documented.
- [ ] Data retention, deletion, export, and backup restore policies exist.
- [ ] Release artifact is signed and checksummed.
- [ ] Security review and threat model are complete.
- [ ] Customer onboarding/support paths exist.
- [ ] Terms, privacy policy, AUP, and DPA are prepared.
- [ ] External evidence gates are passed before any production-ready claim.
