from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib, json, os
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / 'artifacts' / 'live'


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@dataclass(frozen=True)
class EvidenceClosureReceipt:
    gate: str
    status: str
    closed: bool
    files_verified: list[dict[str, Any]]
    artifact: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class CustomerTelemetryValidator:
    def validate(self, telemetry_file: str | None = None) -> EvidenceClosureReceipt:
        telemetry_file = telemetry_file or os.environ.get('ACADIAR_CUSTOMER_TELEMETRY_FILE')
        files = []
        closed = False
        if telemetry_file and Path(telemetry_file).exists():
            p = Path(telemetry_file)
            data = json.loads(p.read_text(encoding='utf-8'))
            closed = bool(data.get('pilot_cohort') and data.get('usage_metrics') is not None and data.get('real_customer_telemetry') is True)
            files.append({'path': str(p), 'sha256': _sha(p), 'keys': sorted(data.keys())})
        status = 'E11_CUSTOMER_TELEMETRY_CLOSED' if closed else 'E11_CUSTOMER_TELEMETRY_PENDING_REAL_PILOT_DATA'
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        artifact = ARTIFACTS / 'customer_telemetry_validation.json'
        artifact.write_text(json.dumps({'gate': 'E11', 'status': status, 'closed': closed, 'files_verified': files, 'generated_at': datetime.now(timezone.utc).isoformat()}, indent=2, sort_keys=True), encoding='utf-8')
        return EvidenceClosureReceipt('E11', status, closed, files, str(artifact))


class ThirdPartySignoffValidator:
    def validate(self, *, security_report: str | None = None, legal_signoff: str | None = None) -> EvidenceClosureReceipt:
        security_report = security_report or os.environ.get('ACADIAR_SECURITY_REPORT_FILE')
        legal_signoff = legal_signoff or os.environ.get('ACADIAR_LEGAL_SIGNOFF_FILE')
        files = []
        for label, path in [('security_report', security_report), ('legal_signoff', legal_signoff)]:
            if path and Path(path).exists():
                p = Path(path); files.append({'label': label, 'path': str(p), 'sha256': _sha(p), 'bytes': p.stat().st_size})
        closed = len(files) == 2
        status = 'E09_E10_THIRD_PARTY_SECURITY_LEGAL_CLOSED' if closed else 'E09_E10_PENDING_THIRD_PARTY_SECURITY_LEGAL_SIGNOFF'
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        artifact = ARTIFACTS / 'third_party_security_legal_validation.json'
        artifact.write_text(json.dumps({'gates': ['E09','E10'], 'status': status, 'closed': closed, 'files_verified': files, 'generated_at': datetime.now(timezone.utc).isoformat()}, indent=2, sort_keys=True), encoding='utf-8')
        return EvidenceClosureReceipt('E09_E10', status, closed, files, str(artifact))
