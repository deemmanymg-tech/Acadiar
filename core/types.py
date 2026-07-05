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


@dataclass
class Claim:
    text: str
    authority: str = Authority.BASE.value
    source: Optional[str] = None
    id: str = field(default_factory=lambda: new_id("clm"))
    evidence_ids: List[str] = field(default_factory=list)
    status: str = ClaimStatus.UNVERIFIED.value
    confidence: float = 0.0
    created_at: float = field(default_factory=now_ts)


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


@dataclass
class RepairPlan:
    claim_id: str
    classification: str
    actions: List[str]
    rollback: RollbackRoute
    test_target: str
    fixture: Optional[str] = None
    id: str = field(default_factory=lambda: new_id("rep"))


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
    UNVERIFIED = "UNVERIFIED"
    SUPPORTED = "SUPPORTED"
    VERIFIED = "VERIFIED"
    DOWNGRADED = "DOWNGRADED"
    QUARANTINED = "QUARANTINED"
    CONTRADICTED = "CONTRADICTED"
    DENIED = "DENIED"
