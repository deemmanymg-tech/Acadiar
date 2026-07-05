from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from acadiar.os_core.control_plane import EventLedger


class ReversalReceiptWriter:
    """Compatibility writer backed by the single EventLedger.

    Older call sites expect ``write(...) -> path that exists``. The returned path
    is now the append-only event ledger, not a new reversal_*.json micro-file.
    This preserves receipt existence while eliminating unbounded micro-file growth.
    """

    def __init__(self, evidence_dir: str = ".evidence/reversals"):
        self.dir = Path(evidence_dir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.ledger = EventLedger()

    def write(self, reversal_type: str, payload: dict) -> str:
        receipt = {
            "receipt_id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "reversal_type": reversal_type,
            **payload,
        }
        event = self.ledger.append("reversal_receipt", receipt, source="reversal-receipt-writer")
        # Keep a tiny derived index for humans, not one file per event.
        index = self.dir / "ledger_pointer.json"
        index.write_text(json.dumps({
            "version": "v16.70-single-control-plane",
            "ledger_path": str(self.ledger.path),
            "last_event_id": event.event_id,
            "last_receipt_id": receipt["receipt_id"],
            "note": "Authoritative receipt lives in the append-only EventLedger.",
        }, indent=2, sort_keys=True), encoding="utf-8")
        return str(self.ledger.path)
