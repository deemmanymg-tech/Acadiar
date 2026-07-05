from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib, json, os
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / 'artifacts' / 'provider_heartbeats'


@dataclass(frozen=True)
class ProviderHeartbeatReceipt:
    status: str
    endpoint_present: bool
    key_fingerprint_present: bool
    live_call_verified: bool
    latency_ms: float | None
    status_code: int | None
    request_id: str | None
    artifact: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ExternalProviderLiveCaller:
    """Real external provider heartbeat using env credentials.

    Env:
    - ACADIAR_PROVIDER_ENDPOINT or ACADIAR_LLM_ENDPOINT
    - E07_PROVIDER_KEY or PROVIDER_API_KEY or ACADIAR_LLM_API_KEY
    Raw keys are never written to disk.
    """

    def heartbeat(self, *, endpoint: str | None = None, model: str | None = None) -> ProviderHeartbeatReceipt:
        import time
        endpoint = endpoint or os.environ.get('ACADIAR_PROVIDER_ENDPOINT') or os.environ.get('ACADIAR_LLM_ENDPOINT')
        key = os.environ.get('E07_PROVIDER_KEY') or os.environ.get('PROVIDER_API_KEY') or os.environ.get('ACADIAR_LLM_API_KEY')
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        fingerprint = hashlib.sha256(key.encode()).hexdigest()[:16] if key else None
        status_code = None; request_id = None; latency_ms = None; ok = False; status = 'E07_KEY_OR_ENDPOINT_MISSING'
        if endpoint and key:
            body = json.dumps({'model': model or os.environ.get('ACADIAR_LLM_MODEL', 'default'), 'messages': [{'role': 'user', 'content': 'heartbeat'}], 'max_tokens': 1}).encode()
            req = Request(endpoint, data=body, headers={'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'})
            start = time.perf_counter()
            try:
                with urlopen(req, timeout=20) as resp:
                    resp.read(2048)
                    latency_ms = round((time.perf_counter() - start) * 1000, 2)
                    status_code = getattr(resp, 'status', None) or 200
                    request_id = resp.headers.get('x-request-id') or resp.headers.get('request-id')
                    ok = 200 <= int(status_code) < 300
                    status = 'E07_CLOSED_LIVE_METADATA_VERIFIED' if ok else 'E07_PROVIDER_NON_2XX'
            except (HTTPError, URLError, TimeoutError, OSError) as exc:
                latency_ms = round((time.perf_counter() - start) * 1000, 2)
                status_code = getattr(exc, 'code', None)
                status = f'E07_PROVIDER_HEARTBEAT_FAILED_{type(exc).__name__}'
        payload = {
            'version': 'v16.72-live-provider-heartbeat',
            'generated_at': datetime.now(timezone.utc).isoformat(),
            'endpoint_present': bool(endpoint),
            'key_fingerprint_present': bool(fingerprint),
            'key_fingerprint': fingerprint,
            'raw_secret_stored': False,
            'status': status,
            'live_call_verified': ok,
            'latency_ms': latency_ms,
            'status_code': status_code,
            'request_id': request_id,
        }
        artifact = ARTIFACTS / 'E07_live_provider_heartbeat.json'
        artifact.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding='utf-8')
        return ProviderHeartbeatReceipt(status, bool(endpoint), bool(fingerprint), ok, latency_ms, status_code, request_id, str(artifact))
