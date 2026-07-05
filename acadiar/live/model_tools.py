from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import json, os
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / 'artifacts' / 'live'

@dataclass(frozen=True)
class LiveModelReceipt:
    status: str
    live_verified: bool
    artifact: str
    details: dict[str, Any]
    def to_dict(self): return asdict(self)

class LiveLLMClient:
    def generate(self, prompt: str, *, endpoint: str | None = None, api_key: str | None = None, model: str | None = None) -> LiveModelReceipt:
        endpoint = endpoint or os.environ.get('ACADIAR_LLM_ENDPOINT')
        api_key = api_key or os.environ.get('ACADIAR_LLM_API_KEY') or os.environ.get('E07_PROVIDER_KEY')
        model = model or os.environ.get('ACADIAR_LLM_MODEL', 'default')
        details = {'endpoint_present': bool(endpoint), 'key_present': bool(api_key), 'model': model, 'text_preview': None}
        ok = False; status = 'LLM_ENDPOINT_OR_KEY_MISSING'
        if endpoint and api_key:
            body = json.dumps({'model': model, 'messages': [{'role': 'user', 'content': prompt}], 'max_tokens': 64}).encode()
            try:
                req = Request(endpoint, data=body, headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'})
                with urlopen(req, timeout=30) as resp:
                    raw = resp.read(20000).decode('utf-8', errors='ignore')
                    details['response_sha256_len'] = len(raw)
                    details['text_preview'] = raw[:300]
                    ok = 200 <= int(getattr(resp, 'status', 200)) < 300
                    status = 'LIVE_LLM_GENERATION_VERIFIED' if ok else 'LIVE_LLM_NON_2XX'
            except (HTTPError, URLError, TimeoutError, OSError) as exc:
                status = f'LIVE_LLM_FAILED_{type(exc).__name__}'; details['error'] = str(exc)
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        artifact = ARTIFACTS / 'live_llm_generation.json'
        artifact.write_text(json.dumps({'status': status, 'live_verified': ok, 'details': details, 'generated_at': datetime.now(timezone.utc).isoformat()}, indent=2, sort_keys=True), encoding='utf-8')
        return LiveModelReceipt(status, ok, str(artifact), details)

class LiveEmbeddingClient:
    def embed(self, text: str, *, endpoint: str | None = None, api_key: str | None = None, model: str | None = None) -> LiveModelReceipt:
        endpoint = endpoint or os.environ.get('ACADIAR_EMBEDDINGS_ENDPOINT')
        api_key = api_key or os.environ.get('ACADIAR_EMBEDDINGS_API_KEY') or os.environ.get('ACADIAR_LLM_API_KEY')
        model = model or os.environ.get('ACADIAR_EMBEDDINGS_MODEL', 'default')
        details = {'endpoint_present': bool(endpoint), 'key_present': bool(api_key), 'model': model, 'embedding_dimensions': 0}
        ok = False; status = 'EMBEDDINGS_ENDPOINT_OR_KEY_MISSING'
        if endpoint and api_key:
            body = json.dumps({'model': model, 'input': text}).encode()
            try:
                req = Request(endpoint, data=body, headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'})
                with urlopen(req, timeout=30) as resp:
                    raw = json.loads(resp.read(2_000_000).decode('utf-8'))
                    emb = None
                    if isinstance(raw, dict) and raw.get('data'):
                        emb = raw['data'][0].get('embedding')
                    details['embedding_dimensions'] = len(emb) if isinstance(emb, list) else 0
                    ok = details['embedding_dimensions'] > 0
                    status = 'LIVE_EMBEDDINGS_VERIFIED' if ok else 'LIVE_EMBEDDINGS_EMPTY'
            except Exception as exc:
                status = f'LIVE_EMBEDDINGS_FAILED_{type(exc).__name__}'; details['error'] = str(exc)
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        artifact = ARTIFACTS / 'live_embeddings.json'
        artifact.write_text(json.dumps({'status': status, 'live_verified': ok, 'details': details, 'generated_at': datetime.now(timezone.utc).isoformat()}, indent=2, sort_keys=True), encoding='utf-8')
        return LiveModelReceipt(status, ok, str(artifact), details)

class QdrantVectorStoreClient:
    def health(self, url: str | None = None) -> LiveModelReceipt:
        url = (url or os.environ.get('QDRANT_URL') or '').rstrip('/')
        ok = False; status = 'QDRANT_URL_MISSING'; details = {'url_present': bool(url)}
        if url:
            try:
                with urlopen(url + '/collections', timeout=10) as resp:
                    raw = resp.read(20000).decode('utf-8', errors='ignore')
                    ok = 200 <= int(getattr(resp, 'status', 200)) < 300
                    status = 'QDRANT_LIVE_VERIFIED' if ok else 'QDRANT_NON_2XX'
                    details['preview'] = raw[:300]
            except Exception as exc:
                status = f'QDRANT_FAILED_{type(exc).__name__}'; details['error'] = str(exc)
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        artifact = ARTIFACTS / 'qdrant_vector_store_health.json'
        artifact.write_text(json.dumps({'status': status, 'live_verified': ok, 'details': details, 'generated_at': datetime.now(timezone.utc).isoformat()}, indent=2, sort_keys=True), encoding='utf-8')
        return LiveModelReceipt(status, ok, str(artifact), details)
