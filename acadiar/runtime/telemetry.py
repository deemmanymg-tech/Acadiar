from __future__ import annotations
import json
from pathlib import Path
from ..core.types import now_ts


class Telemetry:
    """Append-only telemetry sink.

    RECONSTRUCTED-to-spec: `path` is optional. With no path, events are held in
    memory only. With a path, events are also appended to a JSONL file.
    """

    def __init__(self, path=None):
        self.path = Path(path) if path is not None else None
        if self.path is not None:
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self.events = []

    def _persist(self, rec: dict) -> None:
        if self.path is not None:
            with open(self.path, "a") as f:
                f.write(json.dumps(rec, default=str) + "\n")

    def emit(self, event: str, data: dict) -> dict:
        rec = {"at": now_ts(), "event": event, "data": data}
        self.events.append(rec)
        self._persist(rec)
        return rec

    def decision(self, kind=None, verdict=None, receipt=None, **extra) -> dict:
        rec = {
            "event": "runtime_decision",
            "timestamp": now_ts(),
            "kind": kind,
            "verdict": verdict,
            "receipt": receipt,
        }
        if extra:
            rec.update(extra)
        self.events.append(rec)
        self._persist(rec)
        return rec

    def summary(self) -> dict:
        return {"event_count": len(self.events)}
