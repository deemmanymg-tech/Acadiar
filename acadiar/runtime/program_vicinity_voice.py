"""AI system voice + local program-vicinity detector.

This module gives ACADIAR a safe voice/status layer that can detect programs in
its *local software vicinity*: running local processes, common executables on
PATH, and ACADIAR package modules. It does not scan networks, bypass access
controls, inspect private file contents, or surveil other users.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
from shutil import which
from subprocess import run
from typing import Any

VERSION = "v16.45-program-vicinity-voice"
ROOT = Path(__file__).resolve().parents[2]

SENSITIVE_MARKERS = ("key", "secret", "token", "password", "credential", "auth")
COMMON_PROGRAMS = (
    "python", "python3", "node", "npm", "git", "zip", "unzip", "jq", "rg",
    "sqlite3", "curl", "ssh", "chromium", "ffmpeg", "soffice",
)


@dataclass(frozen=True)
class ProgramDetection:
    name: str
    kind: str
    status: str
    path_or_source: str
    risk: str = "LOW"
    note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ProgramVicinityReport:
    version: str
    scan_scope: str
    privacy_boundary: str
    voice_summary: str
    running_processes_count: int
    detected_programs: list[dict[str, Any]]
    acadiar_modules_count: int
    warnings: list[str]
    blocked_capabilities: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _safe_name(text: str) -> str:
    cleaned = text.strip().replace("\x00", " ")[:120]
    for marker in SENSITIVE_MARKERS:
        cleaned = cleaned.replace(marker, "[redacted-marker]")
        cleaned = cleaned.replace(marker.upper(), "[REDACTED-MARKER]")
    return cleaned


def detect_path_programs(programs: tuple[str, ...] = COMMON_PROGRAMS) -> list[ProgramDetection]:
    found: list[ProgramDetection] = []
    for name in programs:
        path = which(name)
        if path:
            found.append(ProgramDetection(name=name, kind="path_executable", status="available", path_or_source=path, note="found on PATH"))
    return found


def detect_running_processes(limit: int = 30) -> tuple[list[ProgramDetection], int, list[str]]:
    warnings: list[str] = []
    try:
        proc = run(["ps", "-eo", "comm="], text=True, capture_output=True, timeout=3, check=False)
    except Exception as exc:
        return [], 0, [f"process_scan_failed:{type(exc).__name__}"]
    names = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    unique = sorted(set(_safe_name(name) for name in names))
    detections = [
        ProgramDetection(name=name, kind="running_process", status="observed", path_or_source="local_ps", note="command name only; arguments not inspected")
        for name in unique[:limit]
    ]
    if len(unique) > limit:
        warnings.append(f"running_processes_truncated:{len(unique)}>{limit}")
    return detections, len(unique), warnings


def detect_acadiar_modules(limit: int = 80) -> list[ProgramDetection]:
    files = sorted((ROOT / "acadiar").rglob("*.py"))
    detections: list[ProgramDetection] = []
    for p in files[:limit]:
        rel = p.relative_to(ROOT).as_posix()
        detections.append(ProgramDetection(name=p.stem, kind="acadiar_module", status="present", path_or_source=rel, note="local ACADIAR module"))
    return detections


def program_vicinity_scan(*, include_processes: bool = True, include_path: bool = True, include_acadiar: bool = True) -> ProgramVicinityReport:
    detections: list[ProgramDetection] = []
    warnings: list[str] = []
    process_count = 0
    if include_processes:
        procs, process_count, proc_warnings = detect_running_processes()
        detections.extend(procs)
        warnings.extend(proc_warnings)
    if include_path:
        detections.extend(detect_path_programs())
    acadiar_count = 0
    if include_acadiar:
        modules = detect_acadiar_modules()
        acadiar_count = len(modules)
        detections.extend(modules)

    voice = (
        f"Program vicinity scan complete. I detected {len(detections)} local software signals: "
        f"{process_count} running program names, PATH tools, and {acadiar_count} ACADIAR modules. "
        "Network scanning, credential inspection, and covert surveillance are blocked."
    )
    return ProgramVicinityReport(
        version=VERSION,
        scan_scope="local_process_names_path_tools_and_acadiar_modules_only",
        privacy_boundary="no network scan, no secret inspection, no command arguments, no private file content scan",
        voice_summary=voice,
        running_processes_count=process_count,
        detected_programs=[d.to_dict() for d in detections],
        acadiar_modules_count=acadiar_count,
        warnings=warnings,
        blocked_capabilities=[
            "network reconnaissance",
            "credential or secret extraction",
            "reading private file contents",
            "process argument harvesting",
            "covert monitoring",
            "malware-style persistence",
        ],
    )
