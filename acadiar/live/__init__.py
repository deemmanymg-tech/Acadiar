"""ACADIAR live tool layer.

Real connectors are implemented as opt-in, evidence-bound functions. They do not
pretend to close gates unless real URLs/credentials/files are supplied locally.
"""
from .http_client import fetch_json, fetch_bytes, LiveFetchReceipt
from .satellite import PublicSatelliteLiveIngestor
from .traffic_camera import TrafficCameraLiveIngestor
from .provider import ExternalProviderLiveCaller
from .deployment import ProductionDeploymentValidator
from .evidence_closure import CustomerTelemetryValidator, ThirdPartySignoffValidator
from .gpu_cluster import GPUClusterManager, KubernetesDeploymentManager
from .model_tools import LiveLLMClient, LiveEmbeddingClient, QdrantVectorStoreClient
from .tool_registry import functional_tool_registry, write_tool_registry

__all__ = [
    'fetch_json', 'fetch_bytes', 'LiveFetchReceipt',
    'PublicSatelliteLiveIngestor', 'TrafficCameraLiveIngestor',
    'ExternalProviderLiveCaller', 'ProductionDeploymentValidator',
    'CustomerTelemetryValidator', 'ThirdPartySignoffValidator',
    'GPUClusterManager', 'KubernetesDeploymentManager',
    'LiveLLMClient', 'LiveEmbeddingClient', 'QdrantVectorStoreClient',
    'functional_tool_registry', 'write_tool_registry',
]
