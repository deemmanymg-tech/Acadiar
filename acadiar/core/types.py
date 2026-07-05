from __future__ import annotations
import time, uuid, hashlib, json
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional, List


def now_ts() -> float:
    return round(time.time(), 6)


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def sha(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()[:16]


class ClaimStatus(str, Enum):
    UNVERIFIED = "UNVERIFIED"
    SUPPORTED = "SUPPORTED"
    VERIFIED = "VERIFIED"
    DOWNGRADED = "DOWNGRADED"
    CONTRADICTED = "CONTRADICTED"


class SafetyVerdict(str, Enum):
    SAFE = "SAFE"
    QUARANTINE = "QUARANTINE"
    DENY = "DENY"
    NEEDS_OPERATOR_GATE = "NEEDS_OPERATOR_GATE"


class Authority(str, Enum):
    BASE = "BASE"
    CLONE = "CLONE"


class PromotionStatus(str, Enum):
    SPEC_LOCKED = "SPEC_LOCKED"
    SCAFFOLD_READY = "SCAFFOLD_READY"
    FIXTURE_READY = "FIXTURE_READY"
    TEST_EXECUTED = "TEST_EXECUTED"
    RUNTIME_EVIDENCED = "RUNTIME_EVIDENCED"
    PROMOTION_GATED = "PROMOTION_GATED"
    BASE_INTEGRATED = "BASE_INTEGRATED"
    EXTERNAL_EVIDENCE_GATE_READY = "EXTERNAL_EVIDENCE_GATE_READY"
    EXTERNALLY_VALIDATED = "EXTERNALLY_VALIDATED"
    DEPLOYMENT_VALIDATED = "DEPLOYMENT_VALIDATED"
    FULLY_READY_CLAIM_ALLOWED = "FULLY_READY_CLAIM_ALLOWED"
    SAAS_RELEASE_CANDIDATE = "SAAS_RELEASE_CANDIDATE"
    SAAS_PRODUCTION_READY = "SAAS_PRODUCTION_READY"


@dataclass
class Evidence:
    claim_id: str
    kind: str
    source: str
    payload: dict = field(default_factory=dict)
    id: str = field(default_factory=lambda: new_id("ev"))
    created_at: float = field(default_factory=now_ts)

    def digest(self) -> str:
        return sha({"kind": self.kind, "source": self.source, "payload": self.payload})


# RECONSTRUCTED-to-spec: flexible dual-signature Claim.
# New-style (post-refactor): Claim(text=..., source=..., ...) exposes
#   .text/.authority/.source/.id/.evidence_ids/.status/.confidence.
# Legacy (pre-refactor, used by supernova/totality/continuity tests):
#   Claim(claim_id, source, scope, owner, status, description, invariant_checked=...)
# Both expose .id and .claim_id so every consumer keeps working.
class Claim:
    def __init__(self, *args, **kwargs):
        legacy = (
            "claim_id" in kwargs
            or "scope" in kwargs
            or "owner" in kwargs
            or "invariant_checked" in kwargs
            or "description" in kwargs
            or len(args) >= 5
        )
        if legacy:
            names = ["claim_id", "source", "scope", "owner", "status", "description"]
            for i, a in enumerate(args):
                if i < len(names):
                    kwargs.setdefault(names[i], a)
            self.claim_id = kwargs.get("claim_id") or new_id("clm")
            self.id = self.claim_id
            self.source = kwargs.get("source")
            self.scope = kwargs.get("scope")
            self.owner = kwargs.get("owner")
            self.status = kwargs.get("status", ClaimStatus.UNVERIFIED.value)
            self.text = kwargs.get("description") or kwargs.get("text") or ""
            self.description = self.text
            self.invariant_checked = bool(kwargs.get("invariant_checked", False))
            self.authority = kwargs.get("authority", Authority.BASE.value)
            self.evidence_ids = list(kwargs.get("evidence_ids", []))
            self.confidence = float(kwargs.get("confidence", 0.0))
        else:
            self.text = args[0] if args else kwargs.get("text", "")
            self.authority = kwargs.get("authority", Authority.BASE.value)
            self.source = kwargs.get("source")
            self.id = kwargs.get("id") or new_id("clm")
            self.claim_id = self.id
            self.evidence_ids = list(kwargs.get("evidence_ids", []))
            self.status = kwargs.get("status", ClaimStatus.UNVERIFIED.value)
            self.confidence = float(kwargs.get("confidence", 0.0))
            self.description = self.text
            self.invariant_checked = bool(kwargs.get("invariant_checked", False))
        self.created_at = now_ts()

    def __repr__(self) -> str:
        return f"Claim(id={self.id!r}, status={self.status!r})"


@dataclass
class AffectedSurface:
    claim_id: str
    files: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    test_targets: List[str] = field(default_factory=list)
    stale_refs: List[str] = field(default_factory=list)
    organ_owner: Optional[str] = None
    risk_zone: str = "low"


@dataclass
class RollbackRoute:
    steps: List[str]
    reversible: bool = True


# RECONSTRUCTED-to-spec: flexible dual-signature RepairPlan.
# Legacy (daedalus.plan_repair): RepairPlan(claim_id, classification, actions,
#   rollback, test_target, fixture=None)
# Spec (reversal tests / daedalus.reversal): RepairPlan(problem_id=,
#   repair_class=, affected_function=, proposed_change=, test_target=,
#   rollback_route=)
# Both vocabularies are kept in sync as aliases; .id is always present.
class RepairPlan:
    def __init__(self, *args, **kwargs):
        spec = any(
            k in kwargs
            for k in ("problem_id", "repair_class", "affected_function", "proposed_change", "rollback_route")
        )
        legacy = any(
            k in kwargs for k in ("claim_id", "classification", "actions", "rollback", "fixture")
        )
        if args and not spec:
            legacy = True
            names = ["claim_id", "classification", "actions", "rollback", "test_target", "fixture"]
            for i, a in enumerate(args):
                if i < len(names):
                    kwargs.setdefault(names[i], a)

        self.id = kwargs.get("id") or new_id("rep")
        self.test_target = kwargs.get("test_target")

        if spec and not legacy:
            self.problem_id = kwargs.get("problem_id")
            self.repair_class = kwargs.get("repair_class")
            self.affected_function = kwargs.get("affected_function")
            self.proposed_change = kwargs.get("proposed_change")
            self.rollback_route = kwargs.get("rollback_route")
            # legacy aliases
            self.claim_id = self.problem_id
            self.classification = self.repair_class
            self.actions = [self.proposed_change] if self.proposed_change else []
            self.rollback = self.rollback_route
            self.fixture = kwargs.get("fixture")
        else:
            self.claim_id = kwargs.get("claim_id")
            self.classification = kwargs.get("classification")
            self.actions = list(kwargs.get("actions", []) or [])
            self.rollback = kwargs.get("rollback")
            self.fixture = kwargs.get("fixture")
            # spec aliases
            self.problem_id = kwargs.get("problem_id") or self.claim_id
            self.repair_class = kwargs.get("repair_class") or self.classification
            self.affected_function = kwargs.get("affected_function") or self.test_target
            self.proposed_change = kwargs.get("proposed_change") or (
                self.actions[0] if self.actions else None
            )
            self.rollback_route = kwargs.get("rollback_route") or self.rollback

    def __repr__(self) -> str:
        return f"RepairPlan(id={self.id!r}, problem_id={self.problem_id!r})"


@dataclass
class Receipt:
    run_id: str
    stage: str
    payload: dict
    id: str = field(default_factory=lambda: new_id("rct"))
    created_at: float = field(default_factory=now_ts)


@dataclass
class HeartbeatPulse:
    run_id: str
    claim_id: str
    status: str
    confidence: float
    contradictions: int = 0
    id: str = field(default_factory=lambda: new_id("pulse"))
    created_at: float = field(default_factory=now_ts)


# --- COMPAT SHIM: legacy promotion/claim status enum (pre-refactor API) ---
class Status(str, Enum):
    SPEC_LOCKED = "SPEC_LOCKED"
    SCAFFOLD_READY = "SCAFFOLD_READY"
    FIXTURE_READY = "FIXTURE_READY"
    TEST_EXECUTED = "TEST_EXECUTED"
    RUNTIME_EVIDENCED = "RUNTIME_EVIDENCED"
    PROMOTION_GATED = "PROMOTION_GATED"
    BASE_INTEGRATED = "BASE_INTEGRATED"
    EXTERNAL_EVIDENCE_GATE_READY = "EXTERNAL_EVIDENCE_GATE_READY"
    EXTERNALLY_VALIDATED = "EXTERNALLY_VALIDATED"
    DEPLOYMENT_VALIDATED = "DEPLOYMENT_VALIDATED"
    FULLY_READY_CLAIM_ALLOWED = "FULLY_READY_CLAIM_ALLOWED"
    SAAS_RELEASE_CANDIDATE = "SAAS_RELEASE_CANDIDATE"
    SAAS_PRODUCTION_READY = "SAAS_PRODUCTION_READY"
    UNVERIFIED = "UNVERIFIED"
    SUPPORTED = "SUPPORTED"
    VERIFIED = "VERIFIED"
    DOWNGRADED = "DOWNGRADED"
    QUARANTINED = "QUARANTINED"
    CONTRADICTED = "CONTRADICTED"
    DENIED = "DENIED"
