import json
import uuid
from datetime import datetime, timezone
from pathlib import Path


class ReversalReceiptWriter:
    def __init__(self, evidence_dir: str = ".evidence/reversals"):
        self.dir = Path(evidence_dir)
        self.dir.mkdir(parents=True, exist_ok=True)

    def write(self, reversal_type: str, payload: dict) -> str:
        receipt = {
            "receipt_id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "reversal_type": reversal_type,
            **payload,
        }
        path = self.dir / f"reversal_{receipt['receipt_id']}.json"
        path.write_text(json.dumps(receipt, indent=2, default=str), encoding="utf-8")
        return str(path)
