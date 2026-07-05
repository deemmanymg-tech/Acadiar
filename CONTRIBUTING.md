# Contributing to Acadiar

Acadiar accepts only changes that preserve the safety contract.

## Required workflow

1. Create a focused branch.
2. Add or update tests for every runtime change.
3. Run `python scripts/run_tests.py`.
4. Run `python -m acadiar.runtime.maturity_cli`.
5. Confirm no demo artifacts remain, especially `tests/test_demo_reversal_regression.py` unless intentionally part of a test.
6. Keep external behavior defensive, owned-surface-only, and operator-gated.

## Design rules

- Prefer deny/quarantine/reverse over implicit allow.
- Prefer local-only fixtures over network calls.
- All risky actions require proof, replay, source binding, operator gate, and receipt.
- Runtime abilities may use mythic names, but implementation must be safe, testable, and non-destructive.

## Pull request checklist

- [ ] Tests added/updated.
- [ ] Full test harness passes.
- [ ] Safety contract unchanged or strengthened.
- [ ] No secret values added.
- [ ] No unauthorized external action introduced.
- [ ] Docs updated when behavior changes.
- [ ] Changelog entry added.
