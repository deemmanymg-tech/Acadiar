# Phase A - Land the infra-side gates on GitHub

Two of the three deployment gates have a half that a repo physically cannot
contain: **runner egress + secret scoping (Gate 2)** and **branch protection on
`main` (Gate 3)**. Code can make them *verifiable*; only you can turn them *on*.
This is the exact sequence that flips them from "assumed" to "enforced."

> Nothing here grants the agent authority. Merges still require a human review
> and a valid operator signature. The agent never pushes, merges, or deploys.

## 1. Create the repo and push

```bash
cd acadiar
git remote add origin git@github.com:<owner>/acadiar.git   # or https URL
git push -u origin main
git push origin --tags
```

## 2. Turn on the CI workflow

`.github/workflows/seed-gate.yml` runs the suite + gauntlet on every PR and push
and exposes two required status checks: `validate` and `require-human-signature`.
After the first push, confirm the run is green under the repo's **Actions** tab.

## 3. Enable branch protection on `main` (Gate 3)

Repo **Settings -> Branches -> Add branch ruleset** (or classic protection) for
`main`, and set:

- [x] **Require a pull request before merging** -> Require **at least 1**
      approving review.
- [x] **Require status checks to pass** -> add `validate` **and**
      `require-human-signature`.
- [x] **Require branches to be up to date before merging.**
- [x] **Do not allow bypassing the above settings** (enforce for admins).
- [x] **Block force pushes** and **restrict deletions** on `main`.

This is what makes "the Validator agent cannot merge" *true* rather than
aspirational: even a compromised automation lacks the human review and cannot
satisfy the signature check.

## 4. Configure runner egress + secret scoping (Gate 2)

See `docs/DEPLOYMENT_HARDENING.md` for the full checklist. Minimum:

- The validation job runs with **no production secrets** in its environment
  (`scan_env_for_secrets()` fails the run if any are present).
- The runner has **network egress disabled** except to the package index it
  needs; the harness `no_network()` blocks in-process sockets as a backstop.
- Production DB / deploy credentials live **only** in the deploy job, which runs
  *after* a human-approved, signed merge - never in the validation job.

## 5. Verify it - one command

```bash
GITHUB_TOKEN=<token-with-repo-scope> \
  python scripts/verify_branch_protection.py --repo <owner>/acadiar --branch main
```

Exit code `0` means branch protection requires both status checks + a human
review + admin enforcement + no force-push/deletion. **Non-zero means a gate is
not actually enforced** - fix the setting and re-run. Wire this same command
into CI so protection can never silently regress.

## Definition of done for Phase A

- [ ] Repo pushed; Actions run is green.
- [ ] Branch protection enabled per step 3.
- [ ] `verify_branch_protection.py` exits 0 against the live repo.
- [ ] Validation job proven to carry no prod secrets and no egress.

Once all four are checked, Gate 2 and Gate 3 are enforced end-to-end, not just
designed.
