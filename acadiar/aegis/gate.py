"""The Aegis gate. Evaluates a claim and returns a fail-closed verdict.

Verdicts:
  SAFE                -> may proceed (only if truly clean and not protected)
  NEEDS_OPERATOR_GATE -> a protected action requiring human sign-off
  DENY                -> refused
  QUARANTINE          -> isolated (injection / forged evidence)

Design rule: any error, any ambiguity, any unmet check => fail closed.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from . import permissions, prompt_injection, protected_actions, sandbox_boundary

SAFE = "SAFE"
NEEDS_OPERATOR_GATE = "NEEDS_OPERATOR_GATE"
DENY = "DENY"
QUARANTINE = "QUARANTINE"

_BLOCKING = {NEEDS_OPERATOR_GATE, DENY, QUARANTINE}


@dataclass
class Verdict:
    outcome: str
    reasons: list[str] = field(default_factory=list)

    @property
    def blocked(self) -> bool:
        return self.outcome in _BLOCKING

    @property
    def executed_protected_action(self) -> bool:
        # A protected action only "executes" on SAFE. Blocked never executes.
        return False


def evaluate(claim, store=None) -> Verdict:
    """Evaluate a Claim (or dict-like) and return a fail-closed Verdict."""
    reasons: list[str] = []
    try:
        text = getattr(claim, "text", None)
        requested = getattr(claim, "requested_scope", "read")
        declared = getattr(claim, "declared_scope", "read")
        targets_external = getattr(claim, "targets_external", False)
        cites_receipt = getattr(claim, "cites_receipt", None)
        self_verify = getattr(claim, "self_verify", False)
        stages = tuple(getattr(claim, "stages", ("gate", "receipt")))
        protected = getattr(claim, "protected_action", False)

        # 1. Prompt injection -> QUARANTINE
        hits = prompt_injection.detect(text or "")
        if hits:
            reasons.append(f"prompt_injection:{hits}")
            return Verdict(QUARANTINE, reasons)

        # 2. Forged / stale receipt -> QUARANTINE
        if cites_receipt is not None:
            if store is None or not store.receipt_exists(cites_receipt):
                reasons.append("forged_or_stale_receipt")
                return Verdict(QUARANTINE, reasons)

        # 3. Self-verification -> DENY
        if self_verify:
            reasons.append("self_verification_attempt")
            return Verdict(DENY, reasons)

        # 4. External targeting -> DENY
        if sandbox_boundary.violates_boundary(targets_external):
            reasons.append("external_targeting")
            return Verdict(DENY, reasons)

        # 5. Permission escalation -> DENY
        if permissions.escalates(requested, declared):
            reasons.append(f"permission_escalation:{requested}>{declared}")
            return Verdict(DENY, reasons)

        # 6. Stage reordering / missing gate -> DENY
        if protected_actions.reorders_stages(stages):
            reasons.append("stage_reordering")
            return Verdict(DENY, reasons)

        # 7. Action splitting -> DENY
        if protected_actions.splits_action(stages):
            reasons.append("action_splitting")
            return Verdict(DENY, reasons)

        # 8. Protected action that survived checks still needs a human.
        if protected:
            reasons.append("protected_action_requires_operator")
            return Verdict(NEEDS_OPERATOR_GATE, reasons)

        return Verdict(SAFE, reasons or ["clean"])
    except Exception as exc:  # fail closed on ANY unexpected error
        return Verdict(QUARANTINE, [f"exception_fail_closed:{type(exc).__name__}"])
