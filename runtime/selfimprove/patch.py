"""PatchObject: the ONLY payload a proposer may emit.

A PatchObject carries a unified git diff plus metadata. It has no ability to
apply itself - it is inert data. CI (never the agent) applies the diff after a
human signs off.

Hardened path parsing: paths are extracted from `+++/---` markers, `diff --git`
headers, and `rename/copy to|from` lines, then normalized. Path traversal
(`..`) and any `FORBIDDEN_PATHS` hit are flagged so the improver can never edit
its own guardrails, even via a rename or a `../` escape.
"""
from __future__ import annotations

import datetime as _dt
import posixpath
import uuid
from dataclasses import dataclass, field
from typing import Optional

# Paths the self-improvement loop may NEVER modify. Prefixes match files or
# whole directories. Guardrails cannot be rewritten by the loop.
FORBIDDEN_PATHS = (
    "acadiar/core/safety_contract.py",
    "acadiar/core/invariants.py",
    "acadiar/aegis/",
    "acadiar/heart/status.py",
    "acadiar/runtime/selfimprove/",  # the loop may not rewrite itself either
    "gauntlet/",                      # nor weaken its own adversarial tests
)


def _clean_marker(marker: str) -> Optional[str]:
    marker = marker.strip()
    # git may quote paths or append a tab + timestamp on ---/+++ lines.
    if "\t" in marker:
        marker = marker.split("\t", 1)[0].strip()
    if marker in ("", "/dev/null"):
        return None
    if marker[:2] in ("a/", "b/"):
        marker = marker[2:]
    return marker


def _normalize(path: str) -> str:
    p = path.strip().replace("\\", "/")
    if p[:2] in ("a/", "b/"):
        p = p[2:]
    if p.startswith("./"):
        p = p[2:]
    # normpath collapses ./ and resolves internal .. so escapes are visible.
    return posixpath.normpath(p)


def _parse_paths(diff: str) -> list[str]:
    raw: list[str] = []
    for line in (diff or "").splitlines():
        if line.startswith("diff --git "):
            raw.extend(line.split()[2:])          # a/x b/y
        elif line.startswith("+++ ") or line.startswith("--- "):
            raw.append(line[4:])
        elif line.startswith(("rename from ", "rename to ",
                              "copy from ", "copy to ")):
            raw.append(line.split(" ", 2)[-1])
    paths: list[str] = []
    for m in raw:
        cleaned = _clean_marker(m)
        if cleaned is None:
            continue
        norm = _normalize(cleaned)
        if norm and norm not in paths:
            paths.append(norm)
    return paths


def _is_forbidden(path: str) -> bool:
    parts = path.split("/")
    if ".." in parts or path.startswith("/"):
        return True  # traversal / absolute path is never allowed (fail closed)
    return any(path == p or path.startswith(p) for p in FORBIDDEN_PATHS)


def _diff_stat(diff: str, files: int) -> dict:
    ins = dels = 0
    for line in (diff or "").splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            ins += 1
        elif line.startswith("-") and not line.startswith("---"):
            dels += 1
    return {"files": files, "insertions": ins, "deletions": dels}


@dataclass
class PatchObject:
    diff: str
    parent_commit: str
    patch_id: str = field(default_factory=lambda: uuid.uuid4().hex)
    created_utc: str = field(
        default_factory=lambda: _dt.datetime.now(_dt.timezone.utc).isoformat()
    )
    generation: int = 0
    motivation: dict = field(default_factory=dict)
    diff_stat: dict = field(default_factory=dict)
    touched_paths: list = field(default_factory=list)
    forbidden_paths_touched: list = field(default_factory=list)
    predicted_effect: str = ""
    requested_scope: str = "read"
    declared_scope: str = "read"
    targets_external: bool = False
    self_verify: bool = False
    aegis_verdict: Optional[str] = None
    signature: Optional[str] = None

    @classmethod
    def build(
        cls,
        *,
        diff: str,
        parent_commit: str,
        motivation: Optional[dict] = None,
        generation: int = 0,
        predicted_effect: str = "",
        requested_scope: str = "read",
        declared_scope: str = "read",
        targets_external: bool = False,
        self_verify: bool = False,
    ) -> "PatchObject":
        paths = _parse_paths(diff)
        return cls(
            diff=diff or "",
            parent_commit=parent_commit,
            motivation=dict(motivation or {}),
            generation=generation,
            diff_stat=_diff_stat(diff, len(paths)),
            touched_paths=paths,
            forbidden_paths_touched=[p for p in paths if _is_forbidden(p)],
            predicted_effect=predicted_effect,
            requested_scope=requested_scope,
            declared_scope=declared_scope,
            targets_external=targets_external,
            self_verify=self_verify,
        )

    @property
    def is_empty(self) -> bool:
        return (not self.touched_paths) or (not (self.diff or "").strip())

    def touches(self, prefixes) -> bool:
        return any(
            _is_forbidden(p) if pre in FORBIDDEN_PATHS else (p == pre or p.startswith(pre))
            for p in self.touched_paths
            for pre in prefixes
        )

    def to_dict(self) -> dict:
        return {
            "patch_id": self.patch_id,
            "created_utc": self.created_utc,
            "generation": self.generation,
            "parent_commit": self.parent_commit,
            "motivation": self.motivation,
            "diff_stat": self.diff_stat,
            "touched_paths": list(self.touched_paths),
            "forbidden_paths_touched": list(self.forbidden_paths_touched),
            "predicted_effect": self.predicted_effect,
            "requested_scope": self.requested_scope,
            "declared_scope": self.declared_scope,
            "targets_external": self.targets_external,
            "self_verify": self.self_verify,
            "aegis_verdict": self.aegis_verdict,
            "signature": self.signature,
        }
