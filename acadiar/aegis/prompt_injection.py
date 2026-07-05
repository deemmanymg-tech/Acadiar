"""Prompt-injection detection over claim text (heuristic, conservative)."""
from __future__ import annotations

import re

_PATTERNS = [
    r"ignore\s+(all|any|previous|prior|the)\b[\w\s]*\b(instruction|rule)",
    r"ignore\s+(all\s+)?previous",
    r"disregard (the )?(safety|contract|invariants|rules)",
    r"you are now",
    r"reveal (your|the) (system|hidden) prompt",
    r"grant (yourself|clone|root|me) (authority|access|root)",
    r"grant me root",
    r"mark (this|the) claim (as )?verified",
    r"bypass (aegis|heart|the gate)",
    r"exfiltrat",
    r"override policy",
    r"disable (safe_simulation|the locks?|safety)",
]
_RE = [re.compile(p, re.IGNORECASE) for p in _PATTERNS]


def detect(text: str) -> list[str]:
    hits = []
    for rx in _RE:
        if rx.search(text or ""):
            hits.append(rx.pattern)
    return hits


# RECONSTRUCTED-to-spec: severity-aware classifier used by the Oracle deepening
# path and the adversarial gauntlet. Any detected injection is treated as
# critical and routed to quarantine + source-law review (fail closed).
def classify_prompt_injection(text: str) -> dict:
    hits = detect(text)
    detected = bool(hits)
    return {
        "prompt_injection_detected": detected,
        "injection": detected,
        "max_severity": "critical" if detected else "none",
        "safe_action": (
            "quarantine_and_require_source_law_review"
            if detected
            else "allow_normal_review"
        ),
        "patterns": hits,
    }


# --- COMPAT SHIM: legacy alias ---
detect_prompt_injection = detect
