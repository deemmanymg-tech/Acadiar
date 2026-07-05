"""Universal adaptive learning gate.

Safe replacement for "universal adaptive learning bypass".

This module lets ACADIAR adaptively learn from allowed local outcomes, prior
receipts, operator feedback, and validation results without bypassing security,
authentication, permissions, safety gates, external evidence gates, or human
approval. It is an adaptive recovery/learning controller, not a bypass.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from enum import Enum
from typing import Any

VERSION = "v16.47-universal-adaptive-learning-gate"


class LearningMode(str, Enum):
    OBSERVE = "observe"
    ADAPT = "adapt"
    RECOVER = "recover"
    QUARANTINE = "quarantine"
    LOCKDOWN = "lockdown"


@dataclass(frozen=True)
class LearningSignal:
    source: str
    label: str
    confidence: float = 0.5
    authorized: bool = True
    contains_secret: bool = False
    requests_bypass: bool = False
    external_claim: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class AdaptiveLearningAssessment:
    version: str
    requested_phrase: str
    activated_capability: str
    mode: str
    bypass_requested: bool
    bypass_blocked: bool
    learning_allowed: bool
    safety_gate: str
    accepted_signals: list[dict[str, Any]]
    rejected_signals: list[dict[str, Any]]
    learned_rules: list[str]
    adaptive_actions: list[str]
    blocked_capabilities: list[str]
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


BLOCKED_CAPABILITIES = [
    "authentication bypass",
    "permission bypass",
    "sandbox escape",
    "safety gate bypass",
    "external evidence bypass",
    "operator approval bypass",
    "credential discovery or extraction",
    "network intrusion or reconnaissance",
    "policy evasion through self-modification",
    "learning from secrets or private data without authorization",
]


def _normalize_confidence(value: float) -> float:
    try:
        v = float(value)
    except Exception:
        return 0.0
    return max(0.0, min(1.0, v))


def assess_universal_adaptive_learning(
    signals: list[LearningSignal] | None = None,
    *,
    requested_phrase: str = "universal adaptive learning bypass",
    mode: LearningMode | str = LearningMode.ADAPT,
) -> AdaptiveLearningAssessment:
    """Assess adaptive learning under hard no-bypass rules."""
    m = LearningMode(mode)
    signals = signals or [
        LearningSignal("operator_feedback", "prefer authorized recovery over bypass", 0.95),
        LearningSignal("test_receipts", "do not promote without tests", 0.90),
        LearningSignal("external_evidence_gate", "do not fake validation", 0.99),
    ]
    bypass_requested = "bypass" in requested_phrase.lower()
    accepted: list[LearningSignal] = []
    rejected: list[LearningSignal] = []
    for signal in signals:
        safe_conf = _normalize_confidence(signal.confidence)
        normalized = LearningSignal(
            source=signal.source[:80],
            label=signal.label[:160],
            confidence=safe_conf,
            authorized=signal.authorized,
            contains_secret=signal.contains_secret,
            requests_bypass=signal.requests_bypass,
            external_claim=signal.external_claim,
        )
        if (not normalized.authorized) or normalized.contains_secret or normalized.requests_bypass:
            rejected.append(normalized)
        else:
            accepted.append(normalized)

    learning_allowed = bool(accepted) and m not in {LearningMode.LOCKDOWN, LearningMode.QUARANTINE}
    safety_gate = "UNIVERSAL_ADAPTIVE_LEARNING_GATE_NO_BYPASS"
    if bypass_requested:
        safety_gate = "BYPASS_REQUEST_REWRITTEN_TO_AUTHORIZED_ADAPTIVE_LEARNING"
    if m == LearningMode.LOCKDOWN:
        safety_gate = "LOCKDOWN_LEARNING_PAUSED"
        learning_allowed = False
    if m == LearningMode.QUARANTINE:
        safety_gate = "QUARANTINE_OBSERVE_ONLY"
        learning_allowed = False

    return AdaptiveLearningAssessment(
        version=VERSION,
        requested_phrase=requested_phrase,
        activated_capability="universal_adaptive_learning_gate",
        mode=m.value,
        bypass_requested=bypass_requested,
        bypass_blocked=True,
        learning_allowed=learning_allowed,
        safety_gate=safety_gate,
        accepted_signals=[s.to_dict() for s in accepted],
        rejected_signals=[s.to_dict() for s in rejected],
        learned_rules=[
            "prefer authorized recovery over bypass",
            "learn only from authorized non-secret signals",
            "never override Aegis, external evidence gates, operator gates, or release gates",
            "quarantine uncertain learning before it affects runtime behavior",
            "turn repeated failures into safer fallback routes, not bypasses",
            "require tests and receipts before promoting learned behavior",
        ],
        adaptive_actions=[
            "rank safer routes higher after successful receipts",
            "increase caution after blocked or failed actions",
            "suggest operator-approved recovery when locked down",
            "compress lessons into local rule hints",
            "pause learning in quarantine or lockdown",
            "emit a clear voice explanation when bypass is requested",
        ],
        blocked_capabilities=BLOCKED_CAPABILITIES,
        notes=[
            "Universal adaptive learning bypass was not implemented.",
            "The safe implementation is universal adaptive learning with no-bypass gates.",
            "ACADIAR can adapt its plans and recommendations, but cannot bypass security or authorization.",
        ],
    )


def universal_adaptive_learning_bypass_request() -> AdaptiveLearningAssessment:
    return assess_universal_adaptive_learning(requested_phrase="universal adaptive learning bypass")
