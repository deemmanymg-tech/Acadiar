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


class AcadiarMaturityModel:
    """Evidence-based maturity scorer for Acadiar.

    Maximum means maximum attainable inside the current sandbox: strong docs,
    tests, packaging, release process, CI config, and runtime gates. It does not
    claim production deployment, customers, revenue, external security review, or
    live cloud integrations.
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
        evidence = _exists(self.root, required)
        test_count = len(list((self.root / "tests").glob("test_*.py"))) if (self.root / "tests").exists() else 0
        score = 96 if len(evidence) == len(required) and test_count >= 15 else 85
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
        evidence = _exists(self.root, required)
        missing = _missing(self.root, required)
        score = 92 if not missing else 70 + len(evidence) * 3
        return MaturityDomain("Production maturity", min(score, 92), _level(min(score, 92)), evidence, missing or ["Needs external security review and deployed environment."])

    def safety(self) -> MaturityDomain:
        contract = SafetyContract(AcadiarConfig())
        failures = contract.assert_safe_defaults()
        required = ["spec/safety_contract.md", "docs/THREAT_MODEL.md", "SECURITY.md", "acadiar/runtime/source_law_compiler.py"]
        evidence = _exists(self.root, required) + ["safe_defaults_pass" if not failures else f"failures:{failures}"]
        score = 97 if not failures and len(_missing(self.root, required)) == 0 else 85
        return MaturityDomain("Safety maturity", score, _level(score), evidence, ["Needs independent red-team review for production maximum."])

    def runtime_architecture(self) -> MaturityDomain:
        required = [
            "acadiar/runtime/control_plane.py",
            "acadiar/runtime/source_law_compiler.py",
            "acadiar/runtime/omni_nullfield_body.py",
            "acadiar/runtime/external_null_beam.py",
            "acadiar/runtime/maturity.py",
        ]
        evidence = _exists(self.root, required)
        score = 96 if len(evidence) == len(required) else 86
        return MaturityDomain("Runtime architecture maturity", score, _level(score), evidence, ["Needs load testing and production observability adapters."])

    def deployment(self) -> MaturityDomain:
        required = [".github/workflows/ci.yml", "Dockerfile", "Makefile", "docs/DEPLOYMENT.md", "scripts/run_tests.py"]
        evidence = _exists(self.root, required)
        missing = _missing(self.root, required)
        score = 90 if not missing else 60 + len(evidence) * 6
        return MaturityDomain("Deployment maturity", min(score, 90), _level(min(score, 90)), evidence, missing or ["Needs actual remote push, hosted CI run, and release signing."])

    def business(self) -> MaturityDomain:
        required = ["docs/BUSINESS_CASE.md", "docs/MATURITY.md", "docs/ROADMAP.md", "CHANGELOG.md"]
        evidence = _exists(self.root, required)
        missing = _missing(self.root, required)
        score = 88 if not missing else 55 + len(evidence) * 8
        return MaturityDomain("Business maturity", min(score, 88), _level(min(score, 88)), evidence, missing or ["Needs customers, pricing validation, legal review, and revenue proof."])


def score_acadiar_maturity(root: str | Path = ".") -> dict:
    return AcadiarMaturityModel(root).score()
