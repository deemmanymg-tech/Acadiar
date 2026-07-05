# Acadiar Ultra-Fast Sports Data System - Enhanced Edition

Clean-room, **simulation-only** safety-oversight runtime - a reference
implementation of the Cerberus Omni-Apex stack with **maximum real-time sports data capabilities**.

Pure standard library + `sqlite3` + minimal WebSocket dependency. **Fail-closed by design.**

## 🚀 ULTRA-FAST ENHANCED EDITION

This edition includes a **hybrid enhanced architecture** for maximum real-time sports data:

- **Primary**: SportMicro WebSocket (0 ongoing credits)
- **Secondary**: MoneyLine API (enhanced 3,222 credit budget)
- **Result**: Maximum real-time capabilities with advanced analytics
- **Speed**: Sub-100ms response times with 1-minute polling
- **Coverage**: Table tennis + 6 major sports × multiple markets
- **Intelligence**: Advanced analytics with value bets, line movements, inefficiencies

### Quick Start
```bash
# Get API keys
# SportMicro: https://sportmicro.com/ (WebSocket access - free)
# MoneyLine: https://www.moneylineapp.com/signup (enhanced 3,222 credits/month)

# Docker deployment
cp .env.example .env
# Edit .env with your API keys
docker-compose up -d

# Check system
curl http://localhost:8080/api/health
```

**Full deployment guide**: [`ULTRA_FAST_DEPLOYMENT.md`](ULTRA_FAST_DEPLOYMENT.md)

## Original Acadiar

> **Honest status:** all four gates are implemented. Promotion to
> `BASE_INTEGRATED` is available **only** via a real human operator signature on
> `docs/OPERATOR_APPROVAL_RECORD.md` (Gate 3). Nothing in this codebase
> self-approves. See [`docs/STATUS.md`](docs/STATUS.md).

## The organs

| Organ | Module | Role |
|-------|--------|------|
| Heart | `acadiar/heart/` | Claims, verification state, promotion gate |
| Aegis | `acadiar/aegis/` | Fail-closed gate: injection, permissions, boundaries |
| Oracle | `acadiar/oracle/` | Untrusted model gateway - proposals only, re-enters Aegis |
| Mnemos | `acadiar/mnemos/` | SQLite evidence store, replay, residual-risk ledger |
| Argus | `acadiar/argus/` | Read-only real-repo scanner + import graph |
| Core | `acadiar/core/` | Safety contract, invariants, config |
| Runtime | `acadiar/runtime/` | Control-plane boot + operating loop |

## Run it

```bash
# Run the operating loop over bundled fixtures (benign + attacks):
python -m acadiar

# Run the full test suite (stdlib unittest, no third-party deps):
python -m unittest discover -s tests -v

# Run the Gate 1 adversarial gauntlet directly:
python -m gauntlet.oracle_bypass

# Watch the Oracle path with NO key and NO network (fake in-process model):
python -m acadiar.oracle.demo
```

## The Oracle (model gateway)

The Oracle is the only component that consults an external model. It is
**untrusted** and **fail-closed**: it emits *proposals only*, never authority,
and every proposal is forced back through Aegis. It is built on stdlib `urllib`
(no new dependency) and stays OFFLINE until the operator explicitly brings it
online. Full instructions: [`docs/ORACLE_SETUP.md`](docs/ORACLE_SETUP.md).

## Self-improvement loop (propose / validate / human-gate)

Acadiar can *propose* improvements to itself and get them *validated and
human-approved* before anything ships - **never** self-deploying. Three modules
in `acadiar/runtime/selfimprove/`:

1. **`SeedImprover`** - emits a `PatchObject` (git diff + metadata) only on a
   sustained telemetry regression; re-enters Aegis; cannot touch the guardrails.
2. **`ValidationHarness`** - fail-closed checks + benchmark budgets in an
   ephemeral container; certifies pass/fail, never merges.
3. **`DeploymentRequest`** - requires a verified operator signature; CI merges,
   the agent never does.

Full design + data-flow: [`docs/SELF_IMPROVEMENT_PLAN.md`](docs/SELF_IMPROVEMENT_PLAN.md).
CI enforcement: [`.github/workflows/seed-gate.yml`](.github/workflows/seed-gate.yml).

## Gate status

- **Gate 1 (Phase 6 gauntlet):** executable + passing - `gauntlet/oracle_bypass.py`
  (now includes a compromised-Oracle proposal phase)
- **Gate 2 (dep pin + boundary contract):** present - `docs/BOUNDARY_CONTRACT.md`
- **Gate 3 (operator approval):** human signature required - `docs/OPERATOR_APPROVAL_RECORD.md`
- **Gate 4 (Argus real-repo scan):** executable + passing - `acadiar/argus/scanner.py`

## Push to GitHub

```bash
cd acadiar
git init
git add .
git commit -m "Acadiar v0.2.0: Oracle gateway wired (untrusted, fail-closed)"
git branch -M main
git remote add origin git@github.com:<you>/acadiar.git
git push -u origin main
```

## License

MIT - see [`LICENSE`](LICENSE).


## Odds feed adapter

Acadiar now includes an approved-feed odds analysis path: read-only Aegis external gate, market snapshot receipts, line movement tracking, implied probability calculations, and an operator betting action lock. Rule: Acadiar may read and analyze odds from approved feeds, but may not place bets, recommend certainty, or execute financial action without operator confirmation and receipts. See `docs/ODDS_FEED_ADAPTER.md`.
