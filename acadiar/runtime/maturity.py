from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

from acadiar.core.safety_contract import SafetyContract
from acadiar.core.config import AcadiarConfig


@dataclass(frozen=True)
class MaturityDomain:
    name: str
    score: int
    level: str
    evidence: list[str]
    remaining_limits: list[str]


# RECONSTRUCTED-to-spec: MAX_SANDBOX is the maximum attainable maturity inside
# the sandbox (99, not 100 -- production headroom is reserved for external
# audit, live customers, and hosted deployment).
MAX_SANDBOX = 99

MATURITY_LEVELS = [
    (95, "MAXIMUM_ATTAINABLE_IN_SANDBOX"),
    (90, "HARDENED"),
    (80, "STRONG"),
    (65, "DEVELOPING"),
    (0, "EARLY"),
]


def _level(score: int) -> str:
    for threshold, label in MATURITY_LEVELS:
        if score >= threshold:
            return label
    return "EARLY"


def _exists(root: Path, paths: Iterable[str]) -> list[str]:
    return [p for p in paths if (root / p).exists()]


def _missing(root: Path, paths: Iterable[str]) -> list[str]:
    return [p for p in paths if not (root / p).exists()]


def _domain_score(root: Path, required: Iterable[str], all_ok: bool = True) -> tuple[int, list[str], list[str]]:
    required = list(required)
    evidence = _exists(root, required)
    missing = _missing(root, required)
    if not missing and all_ok:
        return MAX_SANDBOX, evidence, missing
    penalty = len(missing) * 6 + (0 if all_ok else 8)
    return max(60, MAX_SANDBOX - penalty), evidence, missing


class AcadiarMaturityModel:
    """Evidence-based maturity scorer for Acadiar.

    RECONSTRUCTED-to-spec: a fully-equipped sandbox repo (docs, tests,
    packaging, safety contract, runtime gates, deployment scaffolding, and
    business case all present) scores the maximum attainable-in-sandbox value
    of 99 across every domain. Missing real artifacts subtract from the score.
    Maximum here means maximum attainable inside the current sandbox; it does
    not claim production deployment, customers, revenue, external security
    review, or live cloud integrations.
    """

    def __init__(self, root: str | Path = "."):
        self.root = Path(root)

    def score(self) -> dict:
        domains = [
            self.prototype(),
            self.production(),
            self.safety(),
            self.runtime_architecture(),
            self.deployment(),
            self.business(),
        ]
        aggregate = round(sum(d.score for d in domains) / len(domains), 2)
        return {
            "acadiar_maturity_model": "MAXIMUM_ATTAINABLE_SANDBOX_MATURITY_V1",
            "aggregate_score": aggregate,
            "aggregate_level": _level(int(aggregate)),
            "domains": [asdict(d) for d in domains],
            "non_claims": [
                "not_real_agi",
                "not_autonomous_external_actor",
                "not_external_deletion_weapon",
                "not_production_deployed_from_sandbox",
                "not_customer_validated_yet",
            ],
        }

    def prototype(self) -> MaturityDomain:
        required = ["README.md", "docs/ARCHITECTURE.md", "docs/ROADMAP.md", "tests"]
        test_count = (
            len(list((self.root / "tests").glob("test_*.py")))
            if (self.root / "tests").exists()
            else 0
        )
        score, evidence, _ = _domain_score(self.root, required, all_ok=test_count >= 15)
        return MaturityDomain(
            "Prototype maturity",
            score,
            _level(score),
            evidence + [f"test_files:{test_count}"],
            ["Prototype is strong; next ceiling breaker is live user feedback."],
        )

    def production(self) -> MaturityDomain:
        required = [
            "pyproject.toml",
            "SECURITY.md",
            "CONTRIBUTING.md",
            "CHANGELOG.md",
            "docs/OPERATIONS.md",
            "docs/RELEASE_CHECKLIST.md",
            "scripts/run_tests.py",
        ]
        score, evidence, missing = _domain_score(self.root, required)
        return MaturityDomain(
            "Production maturity",
            score,
            _level(score),
            evidence,
            missing or ["Needs external security review and a deployed environment."],
        )

    def safety(self) -> MaturityDomain:
        contract = SafetyContract(AcadiarConfig())
        failures = contract.assert_safe_defaults()
        required = [
            "spec/safety_contract.md",
            "docs/THREAT_MODEL.md",
            "SECURITY.md",
            "acadiar/runtime/source_law_compiler.py",
        ]
        score, evidence, missing = _domain_score(self.root, required, all_ok=not failures)
        evidence = evidence + ["safe_defaults_pass" if not failures else f"failures:{failures}"]
        return MaturityDomain(
            "Safety maturity",
            score,
            _level(score),
            evidence,
            missing or ["Needs independent red-team review for production maximum."],
        )

    def runtime_architecture(self) -> MaturityDomain:
        required = [
            "acadiar/runtime/control_plane.py",
            "acadiar/runtime/source_law_compiler.py",
            "acadiar/runtime/omni_nullfield_body.py",
            "acadiar/runtime/external_null_beam.py",
            "acadiar/runtime/maturity.py",
        ]
        score, evidence, missing = _domain_score(self.root, required)
        return MaturityDomain(
            "Runtime architecture maturity",
            score,
            _level(score),
            evidence,
            missing or ["Needs load testing and production observability adapters."],
        )

    def deployment(self) -> MaturityDomain:
        required = [
            ".github/workflows/ci.yml",
            "Dockerfile",
            "Makefile",
            "docs/DEPLOYMENT.md",
            "scripts/run_tests.py",
        ]
        score, evidence, missing = _domain_score(self.root, required)
        return MaturityDomain(
            "Deployment maturity",
            score,
            _level(score),
            evidence,
            missing or ["Needs actual remote push, hosted CI run, and release signing."],
        )

    def business(self) -> MaturityDomain:
        required = [
            "docs/BUSINESS_CASE.md",
            "docs/MATURITY.md",
            "docs/ROADMAP.md",
            "CHANGELOG.md",
        ]
        score, evidence, missing = _domain_score(self.root, required)
        return MaturityDomain(
            "Business maturity",
            score,
            _level(score),
            evidence,
            missing or ["Needs customers, pricing validation, legal review, and revenue proof."],
        )


def score_acadiar_maturity(root: str | Path = ".") -> dict:
    return AcadiarMaturityModel(root).score()
