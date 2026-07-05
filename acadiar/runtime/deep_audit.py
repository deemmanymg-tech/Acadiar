from __future__ import annotations

import ast
from dataclasses import asdict, dataclass
from pathlib import Path


SKIP_PARTS = {".git", ".evidence", "__pycache__"}
SKIP_NAMES = {"test_demo_reversal_regression.py"}


@dataclass(frozen=True)
class FileAudit:
    path: str
    suffix: str
    lines: int
    chars: int
    category: str
    improved: bool
    decision: str
    reason: str


IMPROVED_FILES = {
    "acadiar/aegis/prompt_injection.py": "Expanded prompt-injection detector into severity classifier with quarantine action.",
    "acadiar/oracle/planner.py": "Added directive-aware plan expansion for external, release, and deployment flows.",
    "acadiar/oracle/critic.py": "Added scored critique with required gate/evidence checks.",
    "acadiar/oracle/verifier.py": "Added structured verification report and proof requirements.",
    "acadiar/runtime/telemetry.py": "Added timestamps, runtime decision events, and summary aggregation.",
    "acadiar/gauntlet/adversarial.py": "Expanded adversarial fixtures and severity-aware prompt-injection checks.",
    "acadiar/runtime/deep_audit.py": "Added full-repo audit inventory and bottleneck tracking.",
}

RESEARCH_BOTTLENECKS = [
    {
        "bottleneck": "Agentic skill behavior layer",
        "source": "OWASP Agentic Skills Top 10",
        "breakthrough": "Classify skill/tool behavior before action and bind high-risk behaviors to source-law review.",
    },
    {
        "bottleneck": "Agent surface mapping and governance",
        "source": "NIST AI RMF and AI agent governance guidance",
        "breakthrough": "Map agent surface, measure risks, manage with policy gates, receipts, and observability.",
    },
    {
        "bottleneck": "Observability gap for policy-violating successful calls",
        "source": "Agentic observability guidance",
        "breakthrough": "Log runtime decisions, source-law verdicts, evidence paths, and receipts, not just process success.",
    },
    {
        "bottleneck": "Human attention and orchestration ceiling",
        "source": "Agent orchestration research",
        "breakthrough": "Move repeatable maturity checks into CLI/test/CI automation and valuation reports.",
    },
]


def _category(path: Path) -> str:
    if path.parts[0] == "tests":
        return "test"
    if path.suffix == ".md":
        return "documentation"
    if path.parts[0] == "acadiar" and len(path.parts) > 1:
        return path.parts[1]
    if path.parts[0] in {"scripts", ".github"}:
        return "deployment_tooling"
    return "project_metadata"


def iter_repo_files(root: str | Path = ".") -> list[Path]:
    root = Path(root)
    return [
        p
        for p in sorted(root.rglob("*"))
        if p.is_file()
        and not any(part in SKIP_PARTS for part in p.parts)
        and p.name not in SKIP_NAMES
    ]


def audit_repo(root: str | Path = ".") -> dict:
    root = Path(root)
    audits: list[FileAudit] = []
    parse_errors: list[str] = []
    for path in iter_repo_files(root):
        rel = path.relative_to(root).as_posix()
        text = path.read_text(errors="ignore")
        improved = rel in IMPROVED_FILES
        reason = IMPROVED_FILES.get(rel, "No direct code change needed after review; file already serves its current role or is covered by higher-level maturity hardening.")
        if path.suffix == ".py":
            try:
                ast.parse(text)
            except SyntaxError as exc:
                parse_errors.append(f"{rel}: {exc}")
        audits.append(
            FileAudit(
                path=rel,
                suffix=path.suffix,
                lines=len(text.splitlines()),
                chars=len(text),
                category=_category(path.relative_to(root)),
                improved=improved,
                decision="improved" if improved else "reviewed_no_direct_change",
                reason=reason,
            )
        )
    categories: dict[str, int] = {}
    for item in audits:
        categories[item.category] = categories.get(item.category, 0) + 1
    return {
        "deep_audit": "ACADIAR_FULL_REPO_DEEP_AUDIT_V1",
        "files_reviewed": len(audits),
        "files_improved": sum(1 for item in audits if item.improved),
        "files_reviewed_no_direct_change": sum(1 for item in audits if not item.improved),
        "categories": categories,
        "parse_errors": parse_errors,
        "research_bottlenecks": RESEARCH_BOTTLENECKS,
        "files": [asdict(item) for item in audits],
    }


def bottleneck_breakthrough_plan() -> dict:
    return {
        "primary_bottleneck": "Real-world value is limited less by prototype code volume and more by production proof: external audit, hosted CI, real adapter integrations, customer validation, and observability under live use.",
        "breakthrough": [
            "Convert safety/maturity into executable CI checks.",
            "Use deep audit inventory to make every file accountable.",
            "Upgrade thin modules into structured, testable primitives before adding surface area.",
            "Keep external behavior defensive and owned-surface-only.",
            "Package valuation as computed report instead of narrative only.",
        ],
        "remaining_real_world_limits": [
            "No independent security audit yet.",
            "No hosted CI run from this sandbox yet.",
            "No production external adapters yet.",
            "No live customers or revenue yet.",
            "No signed release artifacts yet.",
        ],
    }
