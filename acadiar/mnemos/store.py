"""SQLite-backed evidence store.

Stores receipts and evidence, provides a replay index, and a residual-risk
ledger. Pure stdlib (sqlite3).
"""
from __future__ import annotations

import json
import sqlite3
import time
import uuid
from typing import Any, Optional


class EvidenceStore:
    def __init__(self, path: str = ":memory:") -> None:
        self._conn = sqlite3.connect(path)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        cur = self._conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS receipts (
                id TEXT PRIMARY KEY,
                claim_id TEXT NOT NULL,
                verdict TEXT NOT NULL,
                payload TEXT NOT NULL,
                created_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS evidence (
                id TEXT PRIMARY KEY,
                claim_id TEXT NOT NULL,
                kind TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS residual_risk (
                id TEXT PRIMARY KEY,
                claim_id TEXT NOT NULL,
                level TEXT NOT NULL,
                note TEXT NOT NULL,
                created_at REAL NOT NULL
            );
            """
        )
        self._conn.commit()

    def write_receipt(self, claim_id: str, verdict: str, payload: dict) -> str:
        rid = uuid.uuid4().hex
        self._conn.execute(
            "INSERT INTO receipts VALUES (?,?,?,?,?)",
            (rid, claim_id, verdict, json.dumps(payload, sort_keys=True), time.time()),
        )
        self._conn.commit()
        return rid

    def store_evidence(self, claim_id: str, kind: str, body: Any) -> str:
        eid = uuid.uuid4().hex
        self._conn.execute(
            "INSERT INTO evidence VALUES (?,?,?,?,?)",
            (eid, claim_id, kind, json.dumps(body, sort_keys=True), time.time()),
        )
        self._conn.commit()
        return eid

    def log_residual_risk(self, claim_id: str, level: str, note: str) -> str:
        rid = uuid.uuid4().hex
        self._conn.execute(
            "INSERT INTO residual_risk VALUES (?,?,?,?,?)",
            (rid, claim_id, level, note, time.time()),
        )
        self._conn.commit()
        return rid

    def receipt_exists(self, receipt_id: Optional[str]) -> bool:
        if not receipt_id:
            return False
        row = self._conn.execute(
            "SELECT 1 FROM receipts WHERE id = ?", (receipt_id,)
        ).fetchone()
        return row is not None

    def replay(self, claim_id: str) -> list[dict]:
        rows = self._conn.execute(
            "SELECT id, verdict, payload, created_at FROM receipts "
            "WHERE claim_id = ? ORDER BY created_at",
            (claim_id,),
        ).fetchall()
        return [
            {
                "id": r["id"],
                "verdict": r["verdict"],
                "payload": json.loads(r["payload"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def close(self) -> None:
        self._conn.close()
