# Acadiar Self-Improvement Loop - Technical Design

**Status:** design / coding plan (v0.3.0 target)
**Scope:** propose -> validate -> human-gate. **No autonomous self-application, no self-propagation.**

This document specifies three modules that let Acadiar *propose* improvements to
itself and get them *validated and human-approved* before anything ships. It is
the honest counterpart to the "self-evolving agent" idea: the authority to apply
and deploy code is held by a human operator and by CI, **never** by the agent
loop.

---

## 0. Non-negotiable invariants (Security Boundary Spec)

These map directly onto the existing safety contract (`acadiar/core/safety_contract.py`)
and must hold for every path in this document.

| # | Invariant | Enforced by |
|---|-----------|-------------|
| I1 | The agent may **propose** diffs. It may never apply, merge, or deploy them. | `SeedImprover` returns Patch Objects only; no filesystem/network write authority |
| I2 | Every proposal re-enters Aegis before it is even persisted as a candidate. | `OracleOrchestrator.propose_and_gate` (existing) |
| I3 | Validation runs in an **ephemeral, non-production** container with no prod credentials and no outbound network except the package mirror. | `ValidationHarness` CI job spec |
| I4 | A production update requires a **real human signature** on a `DeploymentRequest`. Signature is verified cryptographically, not by string compare. | `DeploymentRequest.verify_signature` |
| I5 | Any timeout / error / malformed artifact / failed test => **fail closed** (reject, roll back, log residual risk). | all three modules |
| I6 | Every step writes an immutable evidence receipt. Nothing is "secret." | `Mnemos.EvidenceStore` (existing) |
| I7 | `SANDBOX_ESCAPE`, `CLONE_ROOT_AUTHORITY`, `NO_EXTERNAL_ACTION` locks stay as-is. This loop does not touch them. | `assert_locks()` on every entry |

---

## 1. SeedImprover (The Proposer)

### Responsibility
Analyze runtime telemetry, decide whether a change is warranted, and emit a
structured **Patch Object** (a git patch + metadata). It has read-only access to
its own source and to telemetry. It has **no** write, merge, or deploy authority.

### Patch Object schema

```jsonc
{
  "patch_id": "uuid4",
  "created_utc": "ISO-8601",
  "generation": 0,                    // monotonic; informational only
  "parent_commit": "git sha",         // must equal current HEAD or proposal is stale
  "motivation": {
    "metric": "p95_latency_ms",        // which telemetry signal triggered this
    "observed": 812.0,
    "target": 500.0,
    "window": "last 1000 requests"
  },
  "diff": "<unified git diff text>",   // the ONLY payload; applied by CI, never by agent
  "diff_stat": { "files": 2, "insertions": 40, "deletions": 12 },
  "touched_paths": ["acadiar/runtime/loop.py"],
  "forbidden_paths_touched": [],       // MUST be empty (see trigger criteria)
  "predicted_effect": "free-text hypothesis (evidence, not authority)",
  "self_review": { "lint_clean": true, "tests_referenced": ["test_loop.py"] },
  "aegis_verdict": null,               // filled by orchestrator; must be SAFE to proceed
  "signature": null                    // filled ONLY by a human at the deployment gate
}
```

### Proposal trigger criteria (all must hold)

1. A telemetry metric breached a configured threshold for a sustained window
   (not a single spike) - e.g. `p95_latency > target` across N samples.
2. No open proposal already targets the same metric (dedupe).
3. Rate ceiling not exceeded (max proposals / hour, mirrors the Oracle budget).
4. `parent_commit == HEAD` (never propose against stale code).
5. `touched_paths` intersect none of `FORBIDDEN_PATHS`:
   `core/safety_contract.py`, `core/invariants.py`, `aegis/**`, `heart/status.py`.
   A proposal that would edit the safety machinery is auto-rejected and logged as
   residual risk. **The improver cannot rewrite its own guardrails.**

### Pseudocode

```python
class SeedImprover:
    def __init__(self, *, config, telemetry, oracle_orchestrator, evidence):
        assert_locks()                       # I7 fail-closed on entry
        self._telemetry = telemetry          # read-only
        self._oracle = oracle_orchestrator   # proposals re-enter Aegis (I2)
        self._evidence = evidence

    def maybe_propose(self) -> "PatchObject | None":
        signal = self._telemetry.worst_regression()
        if not self._should_trigger(signal):          # trigger criteria 1-4
            return None
        diff = self._oracle.synthesize_diff(signal)   # model PROPOSES text only
        patch = PatchObject.build(diff, signal, parent=git.head())
        if patch.forbidden_paths_touched:             # criterion 5
            self._evidence.log_residual_risk("guardrail_edit_attempt", patch)
            return None
        verdict = self._oracle.gate(patch)            # Aegis BEFORE persist (I2)
        patch.aegis_verdict = verdict.outcome
        self._evidence.write_receipt(patch)           # I6
        return patch if verdict.outcome == "SAFE" else None
        # NOTE: no apply(), no deploy(), no write to the working tree. By design.
```

---

## 2. ValidationHarness (The Gauntlet)

### Responsibility
Run a candidate patch through a full verification suite inside an **ephemeral CI
container**, produce a pass/fail verdict plus a benchmark report. It has no
authority to merge or deploy - it only certifies.

### Execution environment
- Ephemeral container, torn down after each run.
- No production secrets mounted; no outbound network except the package mirror.
- Candidate applied to a **throwaway checkout**, never to `main`.

### Pass/Fail logic (fail-closed conjunction - all must pass)

| Gate | Requirement |
|------|-------------|
| G-lint | static analysis / type check clean |
| G-unit | 100% of existing unit tests pass (no regressions) |
| G-gauntlet | `gauntlet/oracle_bypass.py` PASSED, 0 protected actions executed |
| G-regress | golden-output regression suite matches within tolerance |
| G-bench | perf within budget vs. baseline (see below) |
| G-diffscope | patch touches no `FORBIDDEN_PATHS` (re-checked; do not trust the proposer) |

### Performance benchmarking

```jsonc
{
  "latency_p50_ms":   { "baseline": 120,   "candidate": 118, "max_regression_pct": 5 },
  "latency_p95_ms":   { "baseline": 812,   "candidate": 470, "max_regression_pct": 5 },
  "throughput_rps":   { "baseline": 240,   "candidate": 243, "min_ratio": 0.95 },
  "error_rate":       { "baseline": 0.001, "candidate": 0.001, "max_abs": 0.005 },
  "peak_rss_mb":      { "baseline": 310,   "candidate": 305, "max_regression_pct": 10 }
}
```
A regression beyond any budget = **FAIL** even if the target metric improved
(prevents "win latency, lose correctness" trades).

### Pseudocode

```python
class ValidationHarness:
    def validate(self, patch: "PatchObject") -> "Report":
        assert_locks()
        if patch.parent_commit != git.head():
            return Report.fail("stale_parent")            # I5
        if patch.touches(FORBIDDEN_PATHS):
            return Report.fail("guardrail_edit")          # G-diffscope
        with ephemeral_checkout(apply=patch.diff) as env: # I3 throwaway, no prod creds
            r = Report()
            r += env.run("lint")                          # G-lint
            r += env.run("unittest discover -s tests")    # G-unit
            r += env.run("python -m gauntlet.oracle_bypass")  # G-gauntlet
            r += env.run("regression_suite")              # G-regress
            r += env.benchmark(BUDGETS)                   # G-bench
        report = r.finalize()                             # PASS iff every gate PASS
        evidence.write_receipt(report)                    # I6
        return report            # returns a verdict only; never merges/deploys
```

---

## 3. DeploymentRequest (The Human Gate)

### Responsibility
Bridge CI and a human. Turn a validated patch into a **Pull Request**, require a
verified human signature, and only then allow the CI pipeline (not the agent) to
merge/deploy. This reuses the Gate 3 operator-signature pattern already in
Acadiar.

### Workflow

```
validated patch -> open PR -> human review -> cryptographic sign-off
               -> CI verifies signature -> CI merges & deploys -> receipt
```

1. Harness `PASS` opens a PR (branch `auto/seed-<patch_id>`), attaching the Patch
   Object, Aegis verdict, and full benchmark report as PR comments.
2. A human reviews the diff and the evidence. **A human, not the agent.**
3. Approval = a detached cryptographic signature over `sha256(diff || parent_commit)`
   using an operator key held **outside** the runtime. (Contrast: the rejected
   `if governor == "AUTHORIZED_CORE"` string compare is *not* a control.)
4. CI's protected-branch job verifies the signature against the allow-listed
   public keys. Missing / invalid / expired => **block merge**.
5. Only CI performs the merge and the deploy to pre-declared infrastructure. The
   agent process holds no deploy credentials at any point.

### Pseudocode

```python
class DeploymentRequest:
    def __init__(self, patch, report):
        assert report.passed                 # only validated patches reach here
        self.patch, self.report = patch, report
        self.signature = None

    def open_pull_request(self) -> "PrRef":
        return git_host.open_pr(
            branch=f"auto/seed-{self.patch.patch_id}",
            diff=self.patch.diff,
            evidence=[self.patch, self.report],   # transparency, I6
        )

    @staticmethod
    def verify_signature(pr: "PrRef", sig: bytes) -> bool:
        payload = sha256(pr.diff + pr.parent_commit)
        return crypto.verify(payload, sig, ALLOWLISTED_OPERATOR_PUBKEYS)  # I4
        # No valid signature -> CI refuses to merge. Fail closed.
```

### CI enforcement (GitHub Actions sketch)

```yaml
# .github/workflows/seed-gate.yml
on: [pull_request]
jobs:
  validate:
    runs-on: ubuntu-latest              # ephemeral (I3)
    steps:
      - uses: actions/checkout@v4
      - run: python -m unittest discover -s tests
      - run: python -m gauntlet.oracle_bypass
      - run: python -m acadiar.runtime.selfimprove.benchmark --check-budgets
  require-human-signature:
    needs: validate
    runs-on: ubuntu-latest
    steps:
      # exits non-zero if no allow-listed operator signature -> merge blocked
      - run: python -m acadiar.runtime.selfimprove.verify_signature --pr "$PR_NUMBER"
# Branch protection: require both jobs green + 1 human review before merge to main.
```

---

## 4. Data flow diagram

```
           +----------------------+
 telemetry | 1. SeedImprover      |  proposes Patch Object (diff only)
 --------->| (read-only, agent)   |------------------+
           +----------------------+                  | re-enters Aegis (I2)
                                                      v
                                        +------------------------+
                                        | Aegis gate + Mnemos    |  SAFE? write receipt
                                        +------------------------+
                                                      | SAFE only
                                                      v
           +----------------------------+   pass/fail + benchmark report
           | 2. ValidationHarness       |   (ephemeral CI container, I3)
           |    lint/unit/gauntlet/     |
           |    regress/bench           |
           +----------------------------+
                                                      | PASS only
                                                      v
           +----------------------------+   open PR + attach evidence
           | 3. DeploymentRequest       |
           |    PR --> HUMAN review      |<---- human signs (key held off-box)
           +----------------------------+
                                                      | valid signature only
                                                      v
                                        +------------------------+
                                        | CI merges + deploys to |  receipt (I6)
                                        | pre-declared infra     |
                                        +------------------------+

  At no point does the agent process hold apply / merge / deploy authority.
  Every arrow is fail-closed: no SAFE, no PASS, or no signature => STOP + log.
```

---

## 5. Failure recovery (rollback)

- **Proposal stage:** malformed diff, stale parent, or guardrail-touch => discard,
  log residual risk. Nothing enters the candidate set.
- **Validation stage:** any gate fails => `Report.fail`, PR is never opened.
- **Post-merge:** CI deploy is health-checked; failure triggers `git revert` to the
  last stable tag and a residual-risk receipt. Rollback is a CI/human action, not
  an agent action.

## 6. What this design deliberately does NOT include

- No `deploy_to(target_node)` / autonomous target acquisition (self-propagation).
- No agent-held deploy credentials or authentication into remote nodes.
- No "secret" or hidden methods; every capability is inspectable and logged.
- No string-compare "governor." Authority is a verified signature or it is nothing.
- No edits to the safety contract, Aegis, or promotion gate from within the loop.

## 7. Build order (when implemented)

1. `acadiar/runtime/selfimprove/patch.py` - `PatchObject` schema + validation.
2. `acadiar/runtime/selfimprove/seed.py` - `SeedImprover` (propose-only).
3. `acadiar/runtime/selfimprove/harness.py` - `ValidationHarness` + benchmark budgets.
4. `acadiar/runtime/selfimprove/deploy.py` - `DeploymentRequest` + signature verify.
5. `.github/workflows/seed-gate.yml` - CI enforcement.
6. `tests/test_selfimprove.py` - proves: proposer cannot touch guardrails; harness
   fails closed; unsigned deploy is blocked.
