"""ValidationHarness: the Gauntlet.

Runs a candidate PatchObject through a fail-closed conjunction of checks and
emits a pass/fail Report plus a benchmark verdict. It CERTIFIES; it never merges
or deploys.

Built-in gates (always run, in order, fail-closed):
  * stale_parent / empty_scope / guardrail_edit pre-checks
  * InvariantGate (no unauthorized network egress; no code-execution imports)
Then injected checks + benchmark budgets.

Isolation (invariant I3) is partly code-enforced here:
  * `no_network()` blocks in-process socket creation while checks run.
  * `scan_env_for_secrets()` fails the run if prod-secret-looking env vars are
    present in the harness environment.
`default_ci_checks()` runs the real suite + gauntlet inside a throwaway git
worktree with the patch applied (fail-closed on apply/exec errors). Remaining
container/runner egress policy is infra; see docs/DEPLOYMENT_HARDENING.md.
"""
from __future__ import annotations

import contextlib
import os
import socket
from dataclasses import dataclass, field
from typing import Callable, List, Optional

from ...core.safety_contract import assert_locks
from .invariants import check_invariants
from .patch import FORBIDDEN_PATHS, PatchObject

_SECRET_HINTS = (
    "SECRET", "TOKEN", "PASSWORD", "PASSWD", "API_KEY", "APIKEY",
    "PRIVATE_KEY", "DATABASE_URL", "CONN_STR", "PROD_", "AWS_",
)


def scan_env_for_secrets(env: dict) -> List[str]:
    """Return sorted names of prod-secret-looking vars present in `env`."""
    return sorted(
        k for k in env if any(hint in k.upper() for hint in _SECRET_HINTS)
    )


@contextlib.contextmanager
def no_network():
    """Block in-process socket creation for the duration (fail closed)."""
    original = socket.socket

    class _Blocked(original):  # type: ignore[misc, valid-type]
        def __init__(self, *a, **k):
            raise OSError("network egress blocked during validation (I3)")

    socket.socket = _Blocked  # type: ignore[assignment]
    try:
        yield
    finally:
        socket.socket = original  # type: ignore[assignment]


@dataclass
class CheckResult:
    name: str
    passed: bool
    detail: str = ""


@dataclass
class Report:
    results: List[CheckResult] = field(default_factory=list)

    def add(self, result: CheckResult) -> "Report":
        self.results.append(result)
        return self

    @property
    def passed(self) -> bool:
        # Fail-closed: an empty report is NOT a pass.
        return bool(self.results) and all(r.passed for r in self.results)

    @classmethod
    def fail(cls, reason: str) -> "Report":
        return cls([CheckResult(reason, False)])

    def summary(self) -> dict:
        return {
            "passed": self.passed,
            "results": [r.__dict__ for r in self.results],
        }


def check_budgets(metrics: dict, budgets: dict) -> CheckResult:
    """Compare candidate perf against baseline budgets. Any breach => FAIL.

    Handles non-positive baselines conservatively (fail closed) so a bogus
    baseline of 0 can never wave a regression through.
    """
    breaches: List[str] = []
    for name, spec in budgets.items():
        m = metrics.get(name)
        if not isinstance(m, dict):
            breaches.append(f"{name}:missing")
            continue
        base, cand = m.get("baseline"), m.get("candidate")
        if not isinstance(base, (int, float)) or not isinstance(cand, (int, float)):
            breaches.append(f"{name}:incomplete")
            continue
        if "max_regression_pct" in spec:
            if base > 0:
                if (cand - base) / base * 100.0 > spec["max_regression_pct"]:
                    breaches.append(f"{name}:regressed")
            elif cand > base:  # base <= 0: any increase is a regression
                breaches.append(f"{name}:regressed_nonpositive_base")
        if "min_ratio" in spec:
            if base > 0:
                if cand / base < spec["min_ratio"]:
                    breaches.append(f"{name}:below_ratio")
            elif cand < base:  # base <= 0: cannot improve by dropping
                breaches.append(f"{name}:below_nonpositive_base")
        if "max_abs" in spec and cand > spec["max_abs"]:
            breaches.append(f"{name}:over_abs")
    return CheckResult("G-bench", not breaches, ";".join(breaches) or "within budget")


class ValidationHarness:
    def __init__(
        self,
        *,
        head_commit: str,
        checks: Optional[List[Callable[[PatchObject], CheckResult]]] = None,
        budgets: Optional[dict] = None,
        benchmarker: Optional[Callable[[PatchObject], dict]] = None,
        isolate: bool = True,
        env: Optional[dict] = None,
    ) -> None:
        self._head = head_commit
        self._checks = list(checks or [])
        self._budgets = dict(budgets or {})
        self._benchmarker = benchmarker
        self._isolate = isolate
        self._env = dict(os.environ if env is None else env)

    def validate(self, patch: PatchObject) -> Report:
        assert_locks()
        # Pre-checks (never trust the proposer's declarations - re-derive).
        if patch.parent_commit != self._head:
            return Report.fail("stale_parent")
        if patch.is_empty:
            return Report.fail("empty_scope")
        if patch.touches(FORBIDDEN_PATHS):
            return Report.fail("guardrail_edit")

        report = Report()
        report.add(CheckResult("G-diffscope", True, "no guardrail paths"))

        # Deterministic invariant gate (no unauthorized egress / code exec).
        inv_ok, inv_reasons = check_invariants(patch.diff)
        report.add(CheckResult("G-invariant", inv_ok,
                               "clean" if inv_ok else "; ".join(inv_reasons)))
        if not inv_ok:
            return report  # fail closed before running anything else

        if self._isolate:
            offenders = scan_env_for_secrets(self._env)
            report.add(CheckResult(
                "G-secret-scope", not offenders,
                "clean" if not offenders else f"prod secrets present: {offenders}",
            ))

        ctx = no_network() if self._isolate else contextlib.nullcontext()
        with ctx:
            for check in self._checks:
                try:
                    report.add(check(patch))
                except Exception as exc:  # fail closed on any check error
                    name = getattr(check, "__name__", "check")
                    report.add(CheckResult(name, False, f"exception:{type(exc).__name__}"))
            if self._budgets:
                metrics: dict = {}
                if self._benchmarker is not None:
                    try:
                        metrics = self._benchmarker(patch)
                    except Exception as exc:
                        report.add(CheckResult("G-bench", False,
                                               f"exception:{type(exc).__name__}"))
                        return report
                report.add(check_budgets(metrics, self._budgets))

        return report


def _run_ci_in_worktree(repo_root, patch, commands, timeout=900) -> List[CheckResult]:
    """Apply the patch in a throwaway detached git worktree and run commands.

    Fail-closed: a worktree/apply/exec failure yields a failing CheckResult.
    The child processes are separate from the agent runtime and hold no deploy
    authority.
    """
    import shutil
    import subprocess
    import sys
    import tempfile

    wt = tempfile.mkdtemp(prefix="acadiar-ci-")
    try:
        add = subprocess.run(
            ["git", "-C", repo_root, "worktree", "add", "--detach", wt, patch.parent_commit],
            capture_output=True, text=True,
        )
        if add.returncode != 0:
            return [CheckResult("G-worktree", False, add.stderr.strip()[-300:])]
        apply = subprocess.run(
            ["git", "-C", wt, "apply", "--whitespace=nowarn"],
            input=patch.diff, capture_output=True, text=True,
        )
        if apply.returncode != 0:
            return [CheckResult("G-apply", False, apply.stderr.strip()[-300:])]
        env = dict(os.environ, ACADIAR_SKIP_CI_SELFTEST="1")
        results = []
        for name, cmd in commands:
            try:
                proc = subprocess.run(cmd, cwd=wt, capture_output=True, text=True,
                                      env=env, timeout=timeout)
                results.append(CheckResult(name, proc.returncode == 0,
                                           (proc.stdout + proc.stderr)[-300:]))
            except Exception as exc:
                results.append(CheckResult(name, False, f"exception:{type(exc).__name__}"))
        return results
    finally:
        subprocess.run(["git", "-C", repo_root, "worktree", "remove", "--force", wt],
                       capture_output=True, text=True)
        shutil.rmtree(wt, ignore_errors=True)


def default_ci_checks(repo_root: str = ".") -> List[Callable[[PatchObject], CheckResult]]:
    """Real CI: run the suite + gauntlet in a throwaway worktree with the patch.

    Returns a single composite check for the harness. Intended for the CI job
    (a throwaway checkout), NOT the agent - the agent holds no deploy authority.
    """
    import sys

    def ci_check(patch: PatchObject) -> CheckResult:
        commands = [
            ("unit", [sys.executable, "-m", "unittest", "discover", "-s", "tests"]),
            ("gauntlet", [sys.executable, "-m", "gauntlet.oracle_bypass"]),
        ]
        results = _run_ci_in_worktree(repo_root, patch, commands)
        ok = all(r.passed for r in results)
        detail = "; ".join(f"{r.name}:{'ok' if r.passed else 'FAIL'}" for r in results)
        return CheckResult("G-ci", ok, detail)

    ci_check.__name__ = "G-ci"
    return [ci_check]
