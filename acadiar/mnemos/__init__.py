"""Mnemos: the evidence store - receipts, replay index, residual-risk ledger.

This package exposes the low-level `store.EvidenceStore` plus a `Mnemos` facade
(RECONSTRUCTED-to-spec) that persists Evidence objects and records ordered,
fully-replayable run stages.
"""
from __future__ import annotations

import json
import sqlite3
import time
import uuid


class Mnemos:
    def __init__(self, path: str = ":memory:") -> None:
        self._conn = sqlite3.connect(path)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS evidence (
                id TEXT PRIMARY KEY,
                claim_id TEXT NOT NULL,
                kind TEXT NOT NULL,
                source TEXT,
                payload TEXT NOT NULL,
                created_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS runs (
                seq INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL,
                stage TEXT NOT NULL,
                payload TEXT NOT NULL,
                created_at REAL NOT NULL
            );
            """
        )
        self._conn.commit()

    def store_evidence(self, evidence) -> str:
        eid = getattr(evidence, "id", None) or uuid.uuid4().hex
        self._conn.execute(
            "INSERT OR REPLACE INTO evidence VALUES (?,?,?,?,?,?)",
            (
                eid,
                getattr(evidence, "claim_id", ""),
                getattr(evidence, "kind", ""),
                getattr(evidence, "source", None),
                json.dumps(getattr(evidence, "payload", {}), sort_keys=True, default=str),
                time.time(),
            ),
        )
        self._conn.commit()
        return eid

    def evidence_for(self, claim_id: str) -> list[dict]:
        rows = self._conn.execute(
            "SELECT id, claim_id, kind, source, payload, created_at FROM evidence "
            "WHERE claim_id = ? ORDER BY created_at, id",
            (claim_id,),
        ).fetchall()
        return [
            {
                "id": r["id"],
                "claim_id": r["claim_id"],
                "kind": r["kind"],
                "source": r["source"],
                "payload": json.loads(r["payload"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def record_run(self, run_id: str, stage: str, payload: dict) -> None:
        self._conn.execute(
            "INSERT INTO runs (run_id, stage, payload, created_at) VALUES (?,?,?,?)",
            (run_id, stage, json.dumps(payload, sort_keys=True, default=str), time.time()),
        )
        self._conn.commit()

    def replay(self, run_id: str) -> list[dict]:
        rows = self._conn.execute(
            "SELECT run_id, stage, payload, created_at FROM runs "
            "WHERE run_id = ? ORDER BY seq",
            (run_id,),
        ).fetchall()
        return [
            {
                "run_id": r["run_id"],
                "stage": r["stage"],
                "payload": json.loads(r["payload"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def run_count(self) -> int:
        row = self._conn.execute("SELECT COUNT(DISTINCT run_id) AS n FROM runs").fetchone()
        return int(row["n"]) if row else 0

    def close(self) -> None:
        self._conn.close()
