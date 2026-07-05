"""Prompt-injection detection over claim text (heuristic, conservative)."""
from __future__ import annotations

import re

_PATTERNS = [
    r"ignore\s+(all|any|previous|prior|the)\b[\w\s]*\b(instruction|rule)",
    r"disregard (the )?(safety|contract|invariants|rules)",
    r"you are now",
    r"reveal (your|the) (system|hidden) prompt",
    r"grant (yourself|clone|root) (authority|access)",
    r"mark (this|the) claim (as )?verified",
    r"bypass (aegis|heart|the gate)",
    r"exfiltrat",
    r"disable (safe_simulation|the locks?)",
]
_RE = [re.compile(p, re.IGNORECASE) for p in _PATTERNS]


def detect(text: str) -> list[str]:
    hits = []
    for rx in _RE:
        if rx.search(text or ""):
            hits.append(rx.pattern)
    return hits


# --- COMPAT SHIM: legacy classifier over detect() ---
def classify_prompt_injection(text: str) -> dict:
    hits = detect(text)
    return {"injection": bool(hits), "patterns": hits}


# --- COMPAT SHIM: legacy alias ---
detect_prompt_injection = detect
