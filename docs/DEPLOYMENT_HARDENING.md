# Deployment Hardening Checklist

The self-improvement loop is fail-closed **in code**: the agent can propose but
cannot apply, merge, or deploy, and it cannot touch its own guardrails. Two of
the three audit gates, however, have a real-world half that lives in
infrastructure the repository cannot enforce by itself. This checklist closes
those, and the referenced tooling makes them **verifiable**.

## Gate 1 - SeedImprover cannot execute (code-enforced + optional hardening)

- [x] `SeedImprover` / `PatchObject` contain no `exec`/`eval`/`os.system`/
      `subprocess` path (verified by grep + `tests/test_selfimprove.py`).
- [ ] **Optional OS hardening:** run the agent process under a restricted user
      with a seccomp/AppArmor profile that denies `execve` of shells and denies
      raw sockets, so even a future code regression cannot execute.

## Gate 2 - ValidationHarness isolation

- [x] Harness contains no network code; `no_network()` blocks in-process socket
      creation while checks run (fail-closed, tested).
- [x] `scan_env_for_secrets()` fails the run if prod-secret-looking env vars are
      present in the harness container (tested).
- [ ] **Runner config:** run validation on an ephemeral, GitHub-hosted (or
      throwaway) runner. Do **not** mount production secrets into the validate
      job. `.github/workflows/seed-gate.yml` already scopes the validate job
      without secrets - keep it that way.
- [ ] **Egress policy:** apply a network egress deny-list (or a no-egress
      network) to the validation runner so a check cannot reach prod DBs / APIs.

## Gate 3 - Human signature before production (code-enforced + branch rules)

- [x] `DeploymentRequest` refuses to build on a non-passing report, requires a
      verified HMAC operator signature bound to `sha256(diff || parent ||
      expires_at)` (anti-replay), and exposes no merge/deploy method.
- [ ] **Branch protection on `main`** (enforce with the script below):
  - Require status checks: `validate` **and** `require-human-signature`.
  - Require at least one approving review.
  - Enforce for admins (no bypass).
  - Disable force pushes and branch deletion.
- [ ] **Operator key custody:** store the operator signing key off the runtime
      host (HSM / secrets manager). The runtime never holds it.
- [ ] **Upgrade path:** swap HMAC for asymmetric operator keys when a crypto
      dependency is acceptable (verifier no longer needs the secret).

### Verify branch protection is actually on

```bash
GITHUB_TOKEN=ghp_xxx python scripts/verify_branch_protection.py \
    --repo <owner>/<name> --branch main
```

Exits non-zero if any required protection is missing.

## Run the full proof locally

```bash
python -m unittest discover -s tests        # unit + hardening tests
python -m gauntlet.oracle_bypass            # adversarial gauntlet (6a/6b/6c)
python -m acadiar.runtime.selfimprove.demo  # end-to-end propose->validate->gate
```

All three must report success before a release is considered gap-free.
