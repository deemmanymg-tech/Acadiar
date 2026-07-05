from __future__ import annotations
import json
from pathlib import Path
from typing import Any
ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / 'artifacts'

def functional_tool_registry() -> list[dict[str, Any]]:
    return [
        {'category':'Live satellite','name':'ingest_celestrak_active','call':'PublicSatelliteLiveIngestor().ingest_celestrak_active()','description':'Reads real public CelesTrak orbital JSON when internet is available.','requires':'network','scenario':'Verify active satellite catalog coverage.'},
        {'category':'Live satellite','name':'ingest_nasa_gibs_capabilities','call':'PublicSatelliteLiveIngestor().ingest_nasa_gibs_capabilities()','description':'Reads NASA GIBS public WMTS capabilities.','requires':'network','scenario':'Discover public satellite imagery layers.'},
        {'category':'Live traffic cameras','name':'ingest_json_api','call':'TrafficCameraLiveIngestor().ingest_json_api(url)','description':'Reads operator-supplied public traffic/camera JSON API.','requires':'terms-approved public URL','scenario':'Ingest city/DOT public traffic camera metadata.'},
        {'category':'Live traffic cameras','name':'retrieve_public_image','call':'TrafficCameraLiveIngestor().retrieve_public_image(url)','description':'Downloads one terms-approved public image and stores hash/bytes without identity processing.','requires':'terms-approved public image URL','scenario':'Verify a public road-condition camera snapshot.'},
        {'category':'Provider','name':'heartbeat','call':'ExternalProviderLiveCaller().heartbeat()','description':'Calls configured provider endpoint with env key and stores redacted heartbeat metadata.','requires':'ACADIAR_PROVIDER_ENDPOINT + E07_PROVIDER_KEY','scenario':'Close E07 only after real provider heartbeat.'},
        {'category':'Deployment','name':'validate','call':'ProductionDeploymentValidator().validate()','description':'Checks live health/readiness URL and rollback report file.','requires':'ACADIAR_HEALTH_URL + rollback file','scenario':'Close E08 only after real deployment validation.'},
        {'category':'External evidence','name':'customer telemetry','call':'CustomerTelemetryValidator().validate(file)','description':'Validates real customer pilot telemetry packet.','requires':'real telemetry JSON','scenario':'Close E11 customer pilot evidence.'},
        {'category':'External evidence','name':'security/legal signoff','call':'ThirdPartySignoffValidator().validate(security_report, legal_signoff)','description':'Hashes third-party security and legal/privacy signoff files.','requires':'signed report files','scenario':'Close E09/E10 after external reviews.'},
        {'category':'GPU/cluster','name':'detect_gpus','call':'GPUClusterManager().detect_gpus()','description':'Detects real local NVIDIA GPUs via nvidia-smi.','requires':'GPU host','scenario':'Schedule GPU tasks only when GPUs exist.'},
        {'category':'Kubernetes','name':'apply_if_authorized','call':'KubernetesDeploymentManager().apply_if_authorized()','description':'Validates manifests and applies with kubectl only if ACADIAR_K8S_APPLY=1.','requires':'kubectl + operator env','scenario':'Production cluster rollout.'},
        {'category':'Real AI','name':'LiveLLMClient.generate','call':'LiveLLMClient().generate(prompt)','description':'OpenAI-compatible live LLM call via configured endpoint/key.','requires':'ACADIAR_LLM_ENDPOINT + key','scenario':'Replace echo/stub reasoner with real LLM response.'},
        {'category':'Real AI','name':'LiveEmbeddingClient.embed','call':'LiveEmbeddingClient().embed(text)','description':'Provider-backed real embedding call.','requires':'ACADIAR_EMBEDDINGS_ENDPOINT + key','scenario':'Create real semantic vectors.'},
        {'category':'Vector DB','name':'QdrantVectorStoreClient.health','call':'QdrantVectorStoreClient().health()','description':'Checks live Qdrant vector DB collections endpoint.','requires':'QDRANT_URL','scenario':'Verify real vector database connectivity.'},
    ]

def write_tool_registry(path: str | Path | None = None) -> str:
    path = Path(path) if path else ARTIFACTS / 'ACADIAR_FUNCTIONAL_TOOL_REGISTRY.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({'version':'v16.72-live-tooling','tools':functional_tool_registry()}, indent=2, sort_keys=True), encoding='utf-8')
    return str(path)
