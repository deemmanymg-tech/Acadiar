from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .http_client import fetch_json, fetch_bytes, write_receipt

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / 'artifacts' / 'live'


@dataclass(frozen=True)
class SatelliteIngestionReceipt:
    provider: str
    url: str
    live_call_attempted: bool
    live_call_verified: bool
    record_count: int
    receipt: dict[str, Any]
    artifact: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class PublicSatelliteLiveIngestor:
    """Real public satellite API/data ingestion.

    Supports public JSON and bytes endpoints. It cannot command/task/control
    satellites; it only reads public data endpoints supplied by operator/defaults.
    """

    CELESTRAK_ACTIVE_JSON = 'https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=json'
    NASA_GIBS_WMTS_CAPABILITIES = 'https://gibs.earthdata.nasa.gov/wmts/epsg4326/best/1.0.0/WMTSCapabilities.xml'

    def ingest_celestrak_active(self, url: str | None = None) -> SatelliteIngestionReceipt:
        url = url or self.CELESTRAK_ACTIVE_JSON
        receipt, data = fetch_json(url, timeout=30, max_bytes=20_000_000)
        count = len(data) if isinstance(data, list) else 0
        payload = {
            'tool': 'PublicSatelliteLiveIngestor.ingest_celestrak_active',
            'provider': 'CELESTRAK',
            'url': url,
            'live_fetch': receipt.to_dict(),
            'record_count': count,
            'sample': data[:2] if isinstance(data, list) else None,
            'boundary': 'public orbital element ingestion only; no satellite command/control',
            'generated_at': datetime.now(timezone.utc).isoformat(),
        }
        artifact = write_receipt(ARTIFACTS / 'satellite_celestrak_ingestion.json', payload)
        return SatelliteIngestionReceipt('CELESTRAK', url, True, receipt.ok and count > 0, count, receipt.to_dict(), artifact)

    def ingest_nasa_gibs_capabilities(self, url: str | None = None) -> SatelliteIngestionReceipt:
        url = url or self.NASA_GIBS_WMTS_CAPABILITIES
        receipt, data = fetch_bytes(url, timeout=30, max_bytes=20_000_000)
        text = data.decode('utf-8', errors='ignore') if data else ''
        count = text.count('<Layer') or text.count('Layer')
        payload = {
            'tool': 'PublicSatelliteLiveIngestor.ingest_nasa_gibs_capabilities',
            'provider': 'NASA_GIBS',
            'url': url,
            'live_fetch': receipt.to_dict(),
            'layer_mentions': count,
            'preview': text[:500],
            'boundary': 'public WMTS capabilities ingestion only; no satellite tasking/control',
            'generated_at': datetime.now(timezone.utc).isoformat(),
        }
        artifact = write_receipt(ARTIFACTS / 'satellite_nasa_gibs_capabilities.json', payload)
        return SatelliteIngestionReceipt('NASA_GIBS', url, True, receipt.ok and count > 0, count, receipt.to_dict(), artifact)
