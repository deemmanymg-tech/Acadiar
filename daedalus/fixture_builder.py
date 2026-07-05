"""COMPAT SHIM: legacy fixture builder. toy_claim_fixture() mirrors the committed
fixtures/toy_repo_claim.json (real artifact in the repo).
"""
from __future__ import annotations
import json, os

_FIXTURE = os.path.join(os.path.dirname(__file__), "..", "..", "fixtures", "toy_repo_claim.json")

def toy_claim_fixture() -> dict:
    with open(os.path.abspath(_FIXTURE)) as fh:
        return json.load(fh)
