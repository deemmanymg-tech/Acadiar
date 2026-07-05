from __future__ import annotations
import json
from pathlib import Path
from ..core.types import now_ts


class Telemetry:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.events = []

    def emit(self, event: str, data: dict) -> dict:
        rec = {"at": now_ts(), "event": event, "data": data}
        self.events.append(rec)
        with open(self.path, "a") as f:
            f.write(json.dumps(rec, default=str) + "\n")
        return rec
