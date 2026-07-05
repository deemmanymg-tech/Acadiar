from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any
from urllib.error import URLError, HTTPError
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class LiveFetchReceipt:
    url: str
    ok: bool
    status_code: int | None
    content_type: str | None
    byte_count: int
    sha256: str | None
    fetched_at: str
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _redacted_headers(headers: dict[str, str] | None) -> dict[str, str]:
    out = {}
    for k, v in (headers or {}).items():
        if k.lower() in {'authorization', 'x-api-key', 'api-key'}:
            out[k] = 'REDACTED'
        else:
            out[k] = v
    return out


def fetch_bytes(url: str, *, headers: dict[str, str] | None = None, timeout: float = 20.0, max_bytes: int = 5_000_000) -> tuple[LiveFetchReceipt, bytes]:
    fetched_at = datetime.now(timezone.utc).isoformat()
    try:
        req = Request(url, headers=_redacted_headers(headers))
        # Add real auth headers only after redaction copy has been made for receipt safety.
        if headers:
            for k, v in headers.items():
                req.add_header(k, v)
        with urlopen(req, timeout=timeout) as resp:
            data = resp.read(max_bytes + 1)
            if len(data) > max_bytes:
                data = data[:max_bytes]
            sha = hashlib.sha256(data).hexdigest()
            receipt = LiveFetchReceipt(
                url=url,
                ok=True,
                status_code=getattr(resp, 'status', None) or 200,
                content_type=resp.headers.get('content-type'),
                byte_count=len(data),
                sha256=sha,
                fetched_at=fetched_at,
            )
            return receipt, data
    except (HTTPError, URLError, TimeoutError, OSError) as exc:
        receipt = LiveFetchReceipt(url=url, ok=False, status_code=getattr(exc, 'code', None), content_type=None, byte_count=0, sha256=None, fetched_at=fetched_at, error=f'{type(exc).__name__}: {exc}')
        return receipt, b''


def fetch_json(url: str, *, headers: dict[str, str] | None = None, timeout: float = 20.0, max_bytes: int = 5_000_000) -> tuple[LiveFetchReceipt, Any | None]:
    receipt, data = fetch_bytes(url, headers=headers, timeout=timeout, max_bytes=max_bytes)
    if not receipt.ok:
        return receipt, None
    try:
        return receipt, json.loads(data.decode('utf-8'))
    except Exception as exc:
        return LiveFetchReceipt(**{**receipt.to_dict(), 'ok': False, 'error': f'JSONDecodeError: {exc}'}), None


def write_receipt(path: str | Path, payload: dict[str, Any]) -> str:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str), encoding='utf-8')
    return str(path)
