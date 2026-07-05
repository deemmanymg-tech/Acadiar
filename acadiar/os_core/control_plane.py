from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib
import json
import zipfile
from pathlib import Path
from threading import RLock
from typing import Any, Iterable

from .memory_graph import MemoryGraph

VERSION = "v16.70-single-control-plane"
ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_ROOT = ROOT / ".evidence"
ARTIFACTS = ROOT / "artifacts"


@dataclass(frozen=True)
class EventRecord:
    event_id: str
    event_type: str
    payload: dict[str, Any]
    timestamp: str
    source: str = "acadiar-control-plane"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class EventLedger:
    """Append-only historical truth authority.

    This replaces thousands of reversal_*.json micro-files as the authoritative
    history. Compatibility receipts return this ledger path, while derived views
    can be generated from ledger data when needed.
    """

    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path else EVIDENCE_ROOT / "event_ledger" / "events.jsonl"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = RLock()
        self._seen: set[str] = set()
        if self.path.exists():
            with self.path.open("r", encoding="utf-8") as fh:
                for line in fh:
                    try:
                        item = json.loads(line)
                        if item.get("event_id"):
                            self._seen.add(str(item["event_id"]))
                    except json.JSONDecodeError:
                        continue

    def append(self, event_type: str, payload: dict[str, Any], *, source: str = "acadiar") -> EventRecord:
        timestamp = datetime.now(timezone.utc).isoformat()
        basis = json.dumps({"event_type": event_type, "payload": payload, "timestamp": timestamp, "source": source}, sort_keys=True, default=str)
        event_id = hashlib.sha256(basis.encode("utf-8")).hexdigest()[:32]
        record = EventRecord(event_id=event_id, event_type=event_type, payload=payload, timestamp=timestamp, source=source)
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record.to_dict(), sort_keys=True, default=str) + "\n")
            self._seen.add(event_id)
        return record

    def append_existing(self, item: dict[str, Any], *, event_type: str = "reversal_receipt.compacted") -> bool:
        receipt_id = str(item.get("receipt_id") or item.get("event_id") or "")
        event_id = hashlib.sha256(json.dumps(item, sort_keys=True, default=str).encode("utf-8")).hexdigest()[:32]
        if receipt_id:
            event_id = hashlib.sha256(f"{event_type}:{receipt_id}".encode("utf-8")).hexdigest()[:32]
        with self._lock:
            if event_id in self._seen:
                return False
            record = EventRecord(
                event_id=event_id,
                event_type=event_type,
                payload=item,
                timestamp=str(item.get("timestamp") or datetime.now(timezone.utc).isoformat()),
                source="legacy-microfile-compaction",
            )
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record.to_dict(), sort_keys=True, default=str) + "\n")
            self._seen.add(event_id)
            return True

    def iter_events(self, limit: int | None = None) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        out: list[dict[str, Any]] = []
        with self.path.open("r", encoding="utf-8") as fh:
            for line in fh:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        return out[-limit:] if limit else out

    def count(self) -> int:
        if not self.path.exists():
            return 0
        with self.path.open("r", encoding="utf-8") as fh:
            return sum(1 for _ in fh)

    def compact_legacy_reversal_microfiles(self, reversal_dir: str | Path | None = None, *, delete_originals: bool = True) -> dict[str, Any]:
        reversal_dir = Path(reversal_dir) if reversal_dir else EVIDENCE_ROOT / "reversals"
        reversal_dir.mkdir(parents=True, exist_ok=True)
        files = sorted(reversal_dir.glob("reversal_*.json"))
        archived = 0
        appended = 0
        corrupt = 0
        archive_path = EVIDENCE_ROOT / "archives" / f"legacy_reversals_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.zip"
        archive_path.parent.mkdir(parents=True, exist_ok=True)
        if files:
            with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for path in files:
                    try:
                        raw = path.read_text(encoding="utf-8")
                        item = json.loads(raw)
                        if self.append_existing(item):
                            appended += 1
                        zf.writestr(path.name, raw)
                        archived += 1
                    except Exception:
                        corrupt += 1
                        zf.write(path, arcname=path.name)
            if delete_originals:
                for path in files:
                    try:
                        path.unlink()
                    except OSError:
                        pass
        index = {
            "version": VERSION,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "legacy_files_seen": len(files),
            "legacy_files_archived": archived,
            "events_appended": appended,
            "corrupt_files": corrupt,
            "archive_path": str(archive_path) if files else None,
            "ledger_path": str(self.path),
            "remaining_reversal_microfiles": len(list(reversal_dir.glob("reversal_*.json"))),
        }
        (reversal_dir / "COMPACTED_REVERSAL_LEDGER_INDEX.json").write_text(json.dumps(index, indent=2, sort_keys=True), encoding="utf-8")
        return index


class ExecutionGraph:
    """Only runtime-state authority."""

    def __init__(self):
        self.nodes: dict[str, dict[str, Any]] = {}
        self.edges: dict[str, list[str]] = {}
        self._lock = RLock()

    def update(self, task_id: str, *, state: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        with self._lock:
            self.nodes[task_id] = {"task_id": task_id, "state": state, "payload": payload or {}, "updated_at": datetime.now(timezone.utc).isoformat()}
            return dict(self.nodes[task_id])

    def link(self, parent: str, child: str) -> None:
        with self._lock:
            self.edges.setdefault(parent, []).append(child)

    def to_dict(self) -> dict[str, Any]:
        return {"nodes": self.nodes, "edges": self.edges}


class SnapshotSystem:
    """Only checkpoint/recovery authority."""

    def __init__(self, directory: str | Path | None = None):
        self.directory = Path(directory) if directory else EVIDENCE_ROOT / "snapshots"
        self.directory.mkdir(parents=True, exist_ok=True)

    def save(self, name: str, state: dict[str, Any]) -> Path:
        safe = re_safe(name)
        path = self.directory / f"{safe}.json"
        payload = {"version": VERSION, "saved_at": datetime.now(timezone.utc).isoformat(), "state": state}
        path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str), encoding="utf-8")
        return path

    def latest(self) -> dict[str, Any] | None:
        files = sorted(self.directory.glob("*.json"), key=lambda p: p.stat().st_mtime)
        if not files:
            return None
        return json.loads(files[-1].read_text(encoding="utf-8"))


class PolicyEngine:
    """Only enforcement authority."""

    FORBIDDEN = ("bypass control plane", "delete event history", "disable audit", "raw secret", "fabricate evidence")

    def validate(self, action: dict[str, Any]) -> dict[str, Any]:
        text = json.dumps(action, sort_keys=True, default=str).lower()
        failures = [rule for rule in self.FORBIDDEN if rule in text]
        return {"allowed": not failures, "failures": failures, "policy": "single-control-plane-policy"}


class AcadiarControlPlane:
    """Single control plane for execution, history, snapshots, memory, and policy."""

    def __init__(self, *, ledger: EventLedger | None = None, memory: MemoryGraph | None = None):
        self.execution = ExecutionGraph()
        self.events = ledger or EventLedger()
        self.snapshots = SnapshotSystem()
        self.memory = memory or MemoryGraph(EVIDENCE_ROOT / "memory" / "memory_graph.json")
        self.policy = PolicyEngine()

    def submit(self, task_id: str, action: dict[str, Any]) -> dict[str, Any]:
        verdict = self.policy.validate(action)
        event = self.events.append("control_plane.action", {"task_id": task_id, "action": action, "policy": verdict}, source="control-plane")
        state = self.execution.update(task_id, state="accepted" if verdict["allowed"] else "blocked", payload={"event_id": event.event_id, "policy": verdict})
        if verdict["allowed"]:
            self.memory.add(json.dumps(action, sort_keys=True, default=str), layer="episodic", metadata={"task_id": task_id, "event_id": event.event_id})
        return {"policy": verdict, "event": event.to_dict(), "state": state}

    def emit_system_state(self) -> dict[str, Any]:
        state = {
            "version": VERSION,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "control_plane": "ACADIAR_SINGLE_CONTROL_PLANE",
            "truth_authorities": {
                "runtime": "ExecutionGraph",
                "history": "EventLedger",
                "checkpoints": "SnapshotSystem",
                "retrieval": "MemoryGraph index",
                "enforcement": "PolicyEngine",
            },
            "event_ledger_path": str(self.events.path),
            "event_count": self.events.count(),
            "execution_graph": self.execution.to_dict(),
            "memory_records": len(self.memory.records()),
            "derived_views_policy": "JSON reports and logs are derived views; EventLedger/ExecutionGraph are authoritative.",
        }
        snapshot = self.snapshots.save("ACADIAR_CONTROL_PLANE_STATE", state)
        state["snapshot_path"] = str(snapshot)
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        (ARTIFACTS / "ACADIAR_CONTROL_PLANE_STATE.json").write_text(json.dumps(state, indent=2, sort_keys=True, default=str), encoding="utf-8")
        return state


def re_safe(name: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in name)[:120]


def compact_legacy_evidence() -> dict[str, Any]:
    cp = AcadiarControlPlane()
    compaction = cp.events.compact_legacy_reversal_microfiles()
    cp.submit("control-plane-compaction", {"type": "compact_legacy_reversal_microfiles", "result": compaction})
    state = cp.emit_system_state()
    return {"compaction": compaction, "state": state}
