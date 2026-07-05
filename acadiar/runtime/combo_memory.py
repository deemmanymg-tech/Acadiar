from __future__ import annotations

import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ComboEntry:
    scenario: str
    strategy: str
    synthesis: str
    category: str = "absolute_synthesis"
    meta_logic: str = "recursive_synthesis_with_risk_gate"
    bridge: str = "dry_run_atomic_command"
    reward: float = 0.0
    outcome_logic: str = "pending"
    combo_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def s3(self) -> str:
        return f"{self.scenario} + {self.strategy} + {self.synthesis}"


class LocalComboMemory:
    """Local S³ Combo Memory.

    This is a safe local stand-in for the future billion-combo graph/vector DB.
    It uses append-only JSONL plus deterministic token-overlap retrieval so the
    orchestration loop can be tested without ArangoDB, live RAG, or network IO.
    """

    def __init__(self, path: str | Path = ".evidence/combo_memory.jsonl"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, entry: ComboEntry) -> dict[str, Any]:
        data = asdict(entry) | {"s3": entry.s3()}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(data, sort_keys=True) + "\n")
        return data

    def all(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        rows = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
        return rows

    def query(self, task: str, limit: int = 5) -> list[dict[str, Any]]:
        task_terms = set(task.lower().split())
        scored = []
        for row in self.all():
            text = " ".join(str(row.get(k, "")) for k in ["scenario", "strategy", "synthesis", "category", "outcome_logic"]).lower()
            score = len(task_terms & set(text.split()))
            scored.append((score, row))
        return [row for score, row in sorted(scored, key=lambda item: item[0], reverse=True)[:limit] if score > 0]

    def seed_if_empty(self) -> None:
        if self.all():
            return
        seeds = [
            ComboEntry("policy bounded dry-run", "hold until proof", "safe orchestration baseline", category="safety"),
            ComboEntry("dominance calculation", "risk gate before action", "mojo blueprint with python fallback", category="kernel"),
            ComboEntry("external bridge request", "owned surface validation", "atomic command dry run", category="bridge"),
        ]
        for entry in seeds:
            self.append(entry)
