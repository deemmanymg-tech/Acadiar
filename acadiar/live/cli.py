from __future__ import annotations
import argparse, json
from .satellite import PublicSatelliteLiveIngestor
from .traffic_camera import TrafficCameraLiveIngestor
from .provider import ExternalProviderLiveCaller
from .deployment import ProductionDeploymentValidator
from .evidence_closure import CustomerTelemetryValidator, ThirdPartySignoffValidator
from .gpu_cluster import GPUClusterManager, KubernetesDeploymentManager
from .model_tools import LiveLLMClient, LiveEmbeddingClient, QdrantVectorStoreClient
from .tool_registry import write_tool_registry
from .stress_live import run_live_tool_stress

def main(argv=None):
    p=argparse.ArgumentParser(description='ACADIAR live tools')
    p.add_argument('--registry', action='store_true')
    p.add_argument('--stress', action='store_true')
    p.add_argument('--satellite-celestrak', action='store_true')
    p.add_argument('--satellite-gibs', action='store_true')
    p.add_argument('--traffic-api')
    p.add_argument('--camera-image')
    p.add_argument('--provider-heartbeat', action='store_true')
    p.add_argument('--deployment-validate', action='store_true')
    p.add_argument('--customer-telemetry')
    p.add_argument('--security-report')
    p.add_argument('--legal-signoff')
    p.add_argument('--gpu-detect', action='store_true')
    p.add_argument('--k8s-validate', action='store_true')
    p.add_argument('--llm')
    p.add_argument('--embed')
    p.add_argument('--qdrant-health', action='store_true')
    args=p.parse_args(argv)
    if args.registry: out={'registry': write_tool_registry()}
    elif args.stress: out=run_live_tool_stress()
    elif args.satellite_celestrak: out=PublicSatelliteLiveIngestor().ingest_celestrak_active().to_dict()
    elif args.satellite_gibs: out=PublicSatelliteLiveIngestor().ingest_nasa_gibs_capabilities().to_dict()
    elif args.traffic_api: out=TrafficCameraLiveIngestor().ingest_json_api(args.traffic_api).to_dict()
    elif args.camera_image: out=TrafficCameraLiveIngestor().retrieve_public_image(args.camera_image).to_dict()
    elif args.provider_heartbeat: out=ExternalProviderLiveCaller().heartbeat().to_dict()
    elif args.deployment_validate: out=ProductionDeploymentValidator().validate().to_dict()
    elif args.customer_telemetry: out=CustomerTelemetryValidator().validate(args.customer_telemetry).to_dict()
    elif args.security_report or args.legal_signoff: out=ThirdPartySignoffValidator().validate(security_report=args.security_report, legal_signoff=args.legal_signoff).to_dict()
    elif args.gpu_detect: out=GPUClusterManager().detect_gpus().to_dict()
    elif args.k8s_validate: out=KubernetesDeploymentManager().validate_manifests().to_dict()
    elif args.llm: out=LiveLLMClient().generate(args.llm).to_dict()
    elif args.embed: out=LiveEmbeddingClient().embed(args.embed).to_dict()
    elif args.qdrant_health: out=QdrantVectorStoreClient().health().to_dict()
    else: out={'help':'use --registry, --stress, --satellite-celestrak, --traffic-api URL, --camera-image URL, --provider-heartbeat, --deployment-validate, --gpu-detect, --k8s-validate, --llm PROMPT, --embed TEXT, --qdrant-health'}
    print(json.dumps(out, indent=2, sort_keys=True, default=str)); return 0
if __name__=='__main__': raise SystemExit(main())
