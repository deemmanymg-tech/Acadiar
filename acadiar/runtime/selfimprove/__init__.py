"""Acadiar self-improvement loop: propose -> validate -> human-gate.

Authority to APPLY, MERGE, or DEPLOY code is held by a human operator and by CI,
never by the agent loop. See docs/SELF_IMPROVEMENT_PLAN.md.
"""
from .patch import FORBIDDEN_PATHS, PatchObject
from .invariants import check_invariants, is_authorized
from .seed import SeedImprover, Signal
from .harness import (
    CheckResult,
    Report,
    ValidationHarness,
    check_budgets,
    default_ci_checks,
    no_network,
    scan_env_for_secrets,
)
from .deploy import DeploymentRequest, NotValidated

__all__ = [
    "FORBIDDEN_PATHS",
    "PatchObject",
    "check_invariants",
    "is_authorized",
    "SeedImprover",
    "Signal",
    "CheckResult",
    "Report",
    "ValidationHarness",
    "check_budgets",
    "default_ci_checks",
    "no_network",
    "scan_env_for_secrets",
    "DeploymentRequest",
    "NotValidated",
]
