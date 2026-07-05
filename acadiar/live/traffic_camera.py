from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib
from pathlib import Path
from typing import Any

from .http_client import fetch_json, fetch_bytes, write_receipt

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / 'artifacts' / 'live'
IMAGES = ARTIFACTS / 'camera_images'


@dataclass(frozen=True)
class TrafficIngestionReceipt:
    url: str
    live_call_attempted: bool
    live_call_verified: bool
    record_count: int
    artifact: str
    receipt: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class TrafficCameraLiveIngestor:
    """Real public traffic camera API/image ingestion.

    Operator supplies terms-approved public URLs. This class never controls
    cameras, never bypasses access controls, and never performs identity/plate
    recognition. Image retrieval stores bytes + hash only by default.
    """

    def ingest_json_api(self, url: str) -> TrafficIngestionReceipt:
        receipt, data = fetch_json(url, timeout=25, max_bytes=20_000_000)
        if isinstance(data, list):
            count = len(data)
        elif isinstance(data, dict):
            count = len(data.get('features', data.get('cameras', data.get('items', data)))) if data else 0
        else:
            count = 0
        payload = {
            'tool': 'TrafficCameraLiveIngestor.ingest_json_api',
            'url': url,
            'live_fetch': receipt.to_dict(),
            'record_count': count,
            'schema_type': type(data).__name__ if data is not None else None,
            'boundary': 'public read-only camera/traffic metadata ingestion; no private access or identity processing',
            'generated_at': datetime.now(timezone.utc).isoformat(),
        }
        artifact = write_receipt(ARTIFACTS / 'traffic_camera_api_ingestion.json', payload)
        return TrafficIngestionReceipt(url, True, receipt.ok and count > 0, count, artifact, receipt.to_dict())

    def retrieve_public_image(self, url: str, *, save_image: bool = True) -> TrafficIngestionReceipt:
        receipt, data = fetch_bytes(url, timeout=25, max_bytes=10_000_000)
        content_type = (receipt.content_type or '').lower()
        looks_image = content_type.startswith('image/') or url.lower().split('?')[0].endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif'))
        image_path = None
        if receipt.ok and looks_image and save_image:
            IMAGES.mkdir(parents=True, exist_ok=True)
            ext = '.jpg'
            if 'png' in content_type: ext = '.png'
            elif 'webp' in content_type: ext = '.webp'
            elif 'gif' in content_type: ext = '.gif'
            image_path = IMAGES / (hashlib.sha256(url.encode()).hexdigest()[:16] + ext)
            image_path.write_bytes(data)
        payload = {
            'tool': 'TrafficCameraLiveIngestor.retrieve_public_image',
            'url': url,
            'live_fetch': receipt.to_dict(),
            'looks_like_image': looks_image,
            'saved_image': str(image_path) if image_path else None,
            'identity_processing': False,
            'plate_recognition': False,
            'boundary': 'retrieves a public image only when terms allow; no camera control or identity extraction',
            'generated_at': datetime.now(timezone.utc).isoformat(),
        }
        artifact = write_receipt(ARTIFACTS / 'traffic_camera_image_retrieval.json', payload)
        return TrafficIngestionReceipt(url, True, receipt.ok and looks_image, 1 if receipt.ok and looks_image else 0, artifact, receipt.to_dict())
