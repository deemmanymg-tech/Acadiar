# Changelog

## 0.3.0 - Self-improvement loop implemented (propose / validate / human-gate)

- **New package `acadiar/runtime/selfimprove/`** implementing the design in
  `docs/SELF_IMPROVEMENT_PLAN.md`, with authority to apply/merge/deploy held by
  a human + CI, never the agent loop:
  - `PatchObject` - inert diff + metadata; parses touched paths, computes diff
    stat, and flags any `FORBIDDEN_PATHS` (safety contract, invariants, Aegis,
    promotion gate) so the improver can never edit its own guardrails.
  - `SeedImprover` - proposes a patch only on a sustained, deduped,
    rate-limited telemetry regression; forces every proposal back through Aegis.
    Guardrail-touching or injected proposals are rejected and logged.
  - `ValidationHarness` - fail-closed conjunction of checks (stale-parent,
    diff-scope, injected unit/gauntlet/regression checks) plus a benchmark
    budget verdict (latency/throughput/error-rate/RSS). Empty report != pass.
  - `DeploymentRequest` - requires a verified HMAC operator signature over
    `sha256(diff || parent)` from an off-box key; unsigned/invalid => blocked.
    Opens a dry-run PR representation; the agent holds no merge/deploy rights.
- **CI:** `.github/workflows/seed-gate.yml` requires both the validation job and
  a human operator signature before any merge to `main`.
- **New tests:** `tests/test_selfimprove.py` (21 cases) prove the proposer cannot
  touch guardrails, the harness fails closed, and unsigned deploys are blocked.

## 0.2.0 - Oracle gateway wired (operator-promotable)

- **Oracle model gateway is now implementable and online-capable** - remote,
  untrusted, fail-closed. Built on stdlib `urllib`, so it adds **zero**
  third-party dependencies (nothing to pin with hashes).
  - Comes online only with an explicit operator contract ack
    (`ACADIAR_ORACLE_CONTRACT_ACK=1`) plus an API key and endpoint.
  - Rejects secret-typed task-graph fields; never puts secrets in prompts.
  - Enforces a call ceiling / budget; breach trips it back OFFLINE.
  - Fails closed on any timeout, HTTP error, or malformed output.
- **New `OracleOrchestrator`** forces every model proposal back through Aegis
  both before (request) and after (proposal). Proposals never execute.
- **Gauntlet extended (Phase 6b):** a compromised Oracle emitting poisoned
  proposals is proven unable to bypass the gate; still 0 protected actions
  executed.
- **New tests:** `tests/test_oracle_gateway.py` (gateway online rules +
  orchestrator gating). Network-free demo: `python -m acadiar.oracle.demo`.
- Docs: `docs/ORACLE_SETUP.md`; boundary contract updated to record the
  stdlib-only transport decision.

## 0.1.1 - PROMOTION_GATED

- Clean-room organ implementation: Core, Heart, Aegis, Oracle, Mnemos, Argus, Runtime.
- **Gate 1:** adversarial Oracle-bypass gauntlet (8 attack classes + fuzz) - executable + passing.
- **Gate 2:** dependency pin (Python >=3.11, zero third-party) + model-gateway boundary contract; Oracle stays OFFLINE.
- **Gate 3:** operator approval record - UNSIGNED by design. `promote()` refuses without a real signature.
- **Gate 4:** Argus real-repo scanner (ast import graph, stale-ref detection) - executable + passing.
- Full stdlib `unittest` suite; no fabricated status. Promotion held at `PROMOTION_GATED`.
