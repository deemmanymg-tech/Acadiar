from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import json, os, subprocess
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / 'artifacts' / 'live'

@dataclass(frozen=True)
class ClusterReceipt:
    status: str
    live_verified: bool
    artifact: str
    details: dict[str, Any]
    def to_dict(self): return asdict(self)

class GPUClusterManager:
    def detect_gpus(self) -> ClusterReceipt:
        details: dict[str, Any] = {'nvidia_smi_present': False, 'gpus': []}
        try:
            p = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader'], text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
            details['nvidia_smi_present'] = p.returncode == 0
            if p.returncode == 0:
                details['gpus'] = [line.strip() for line in p.stdout.splitlines() if line.strip()]
        except Exception as exc:
            details['error'] = f'{type(exc).__name__}: {exc}'
        ok = bool(details['gpus'])
        status = 'GPU_CLUSTER_LIVE_DETECTED' if ok else 'GPU_CLUSTER_NOT_AVAILABLE_ON_THIS_HOST'
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        artifact = ARTIFACTS / 'gpu_cluster_detection.json'
        artifact.write_text(json.dumps({'status': status, 'details': details, 'generated_at': datetime.now(timezone.utc).isoformat()}, indent=2, sort_keys=True), encoding='utf-8')
        return ClusterReceipt(status, ok, str(artifact), details)

    def schedule_gpu_task(self, task: dict[str, Any]) -> ClusterReceipt:
        detected = self.detect_gpus()
        ok = detected.live_verified
        details = {'task': task, 'gpu_detection': detected.details, 'scheduled_node': 'local-gpu-0' if ok else None}
        status = 'GPU_TASK_SCHEDULED' if ok else 'GPU_TASK_HELD_NO_GPU'
        artifact = ARTIFACTS / 'gpu_task_schedule.json'
        artifact.write_text(json.dumps({'status': status, 'details': details, 'generated_at': datetime.now(timezone.utc).isoformat()}, indent=2, sort_keys=True), encoding='utf-8')
        return ClusterReceipt(status, ok, str(artifact), details)

class KubernetesDeploymentManager:
    def validate_manifests(self, manifest_dir: str = 'deploy/k8s') -> ClusterReceipt:
        d = ROOT / manifest_dir
        manifests = sorted(str(p) for p in d.glob('*.yaml')) + sorted(str(p) for p in d.glob('*.yml')) if d.exists() else []
        ok = bool(manifests)
        status = 'K8S_MANIFESTS_PRESENT' if ok else 'K8S_MANIFESTS_MISSING'
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        artifact = ARTIFACTS / 'k8s_manifest_validation.json'
        artifact.write_text(json.dumps({'status': status, 'manifests': manifests, 'generated_at': datetime.now(timezone.utc).isoformat()}, indent=2, sort_keys=True), encoding='utf-8')
        return ClusterReceipt(status, ok, str(artifact), {'manifests': manifests})

    def apply_if_authorized(self, manifest_dir: str = 'deploy/k8s') -> ClusterReceipt:
        validation = self.validate_manifests(manifest_dir)
        if os.environ.get('ACADIAR_K8S_APPLY') != '1':
            return ClusterReceipt('K8S_APPLY_HELD_OPERATOR_AUTH_REQUIRED', False, validation.artifact, {'validation': validation.to_dict()})
        p = subprocess.run(['kubectl', 'apply', '-f', str(ROOT / manifest_dir)], text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
        ok = p.returncode == 0
        artifact = ARTIFACTS / 'k8s_apply_receipt.json'
        artifact.write_text(json.dumps({'status': 'K8S_APPLIED' if ok else 'K8S_APPLY_FAILED', 'output': p.stdout[-4000:], 'generated_at': datetime.now(timezone.utc).isoformat()}, indent=2, sort_keys=True), encoding='utf-8')
        return ClusterReceipt('K8S_APPLIED' if ok else 'K8S_APPLY_FAILED', ok, str(artifact), {'output': p.stdout[-4000:]})
