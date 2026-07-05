"""Audit GitHub branch protection so Gate 3 is verifiable, not assumed.

The DeploymentRequest code proves the *agent* can't merge, but "merge is
blocked until CI passes AND a human signs" only holds if branch protection is
actually enabled on the repo host. This script queries the GitHub REST API and
fails (non-zero exit) if protection is missing or too weak.

Usage:
    GITHUB_TOKEN=ghp_xxx python scripts/verify_branch_protection.py \\
        --repo owner/name --branch main

Required protections (all must hold):
  * required status checks include the seed-gate jobs
  * at least one required approving review
  * admins are NOT exempt (enforce_admins)
  * force pushes and deletions are disabled

Stdlib only (urllib); no third-party deps.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

REQUIRED_CHECKS = {"validate", "require-human-signature"}


def _get(url: str, token: str) -> dict:
    req = urllib.request.Request(url)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def audit(repo: str, branch: str, token: str) -> list[tuple[str, bool, str]]:
    base = f"https://api.github.com/repos/{repo}/branches/{branch}/protection"
    findings: list[tuple[str, bool, str]] = []
    try:
        p = _get(base, token)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return [("branch_protection_enabled", False,
                     "no protection configured on this branch")]
        raise

    checks = set(
        (p.get("required_status_checks", {}) or {}).get("contexts", [])
    )
    missing = REQUIRED_CHECKS - checks
    findings.append(("required_status_checks", not missing,
                     "present" if not missing else f"missing: {sorted(missing)}"))

    reviews = p.get("required_pull_request_reviews") or {}
    count = reviews.get("required_approving_review_count", 0)
    findings.append(("required_reviews", count >= 1, f"count={count}"))

    enforce_admins = (p.get("enforce_admins", {}) or {}).get("enabled", False)
    findings.append(("enforce_admins", bool(enforce_admins),
                     "admins bound" if enforce_admins else "admins EXEMPT"))

    force = (p.get("allow_force_pushes", {}) or {}).get("enabled", True)
    findings.append(("force_pushes_disabled", not force,
                     "disabled" if not force else "ALLOWED"))

    deletions = (p.get("allow_deletions", {}) or {}).get("enabled", True)
    findings.append(("deletions_disabled", not deletions,
                     "disabled" if not deletions else "ALLOWED"))

    return findings


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", required=True, help="owner/name")
    ap.add_argument("--branch", default="main")
    args = ap.parse_args(argv)

    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("FAIL: GITHUB_TOKEN not set", file=sys.stderr)
        return 2

    findings = audit(args.repo, args.branch, token)
    ok = all(passed for _, passed, _ in findings)
    for name, passed, detail in findings:
        print(f"[{'PASS' if passed else 'FAIL'}] {name}: {detail}")
    print("BRANCH PROTECTION OK" if ok else "BRANCH PROTECTION INSUFFICIENT")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
