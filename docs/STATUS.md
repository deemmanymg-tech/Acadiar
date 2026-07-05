# Acadiar Status

**Version:** 0.1.1
**Core state:** `RUNTIME_EVIDENCED`
**Promotion state:** `PROMOTION_GATED` (NOT `BASE_INTEGRATED`)

This repository is a clean-room reference implementation of the Cerberus
Omni-Apex oversight stack. It is **simulation-only** and takes **no external
actions**. It is honest about its own status: the core runs and is tested, but
promotion to `BASE_INTEGRATED` is deliberately withheld pending a real operator
signature (Gate 3).

## Gate ledger

| Gate | What it proves | State in this repo |
|------|----------------|--------------------|
| 1. Phase 6 gauntlet | Oracle can never bypass Heart/Aegis | **Executable + passing** (`gauntlet/oracle_bypass.py`, `tests/test_gauntlet_oracle_bypass.py`) |
| 2. Dep pin + boundary contract | No unpinned/untrusted model wiring | **Present** (`pyproject.toml` pin + `docs/BOUNDARY_CONTRACT.md`); gateway stays OFFLINE |
| 3. Operator approval | Human sign-off for promotion | **UNSIGNED** (`docs/OPERATOR_APPROVAL_RECORD.md`) - yours to sign |
| 4. Argus real-repo scan | Scans a real tree, not declared surfaces | **Executable + passing** (`acadiar/argus/scanner.py`, `tests/test_argus_scan.py`) |

> Gates 1, 2, and 4 are implemented and covered by tests **in this repo**.
> Gate 3 is intentionally not satisfied - no code path self-approves promotion.
> `heart.status.promote()` raises unless a real signature is supplied.
