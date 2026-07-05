"""Argus: read-only repository scanner. Walks a real tree, builds an import
graph, maps test targets, and flags stale references.

This package exposes the low-level `repo_map.RepoMap` plus an `Argus` facade
(RECONSTRUCTED-to-spec) that turns a claim + declared change into an
`AffectedSurface` with a risk zone.
"""
from __future__ import annotations

from ..core.types import AffectedSurface

_SECURITY_MARKERS = (
    "auth", "secret", "credential", "token", "password", "key",
    "gate", "safety", "aegis", "permission", "crypto",
)


class Argus:
    def __init__(self, root=None):
        self.root = root

    def map_surface(self, claim, declared: dict) -> AffectedSurface:
        declared = declared or {}
        files = list(declared.get("files", []))
        deps = list(declared.get("dependencies", []))
        test_targets = list(declared.get("test_targets", []))
        stale = list(declared.get("stale_refs", []))
        organ_owner = declared.get("organ_owner")

        security_critical = bool(declared.get("security_critical")) or any(
            marker in str(f).lower() for f in files for marker in _SECURITY_MARKERS
        )
        if security_critical:
            risk = "high"
        elif files and test_targets:
            risk = "medium"
        else:
            risk = "low"

        return AffectedSurface(
            claim_id=getattr(claim, "id", getattr(claim, "claim_id", None)),
            files=files,
            dependencies=deps,
            test_targets=test_targets,
            stale_refs=stale,
            organ_owner=organ_owner,
            risk_zone=risk,
        )

    def organ_coverage(self, surface: AffectedSurface) -> float:
        return 1.0 if getattr(surface, "test_targets", None) else 0.0
