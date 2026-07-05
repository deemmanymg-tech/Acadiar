# ACADIAR Live Tools v16.72

Live connectors are opt-in and evidence-bound. They perform real HTTP/provider/GPU/Kubernetes checks when operator supplies network, credentials, URLs, files, and cluster access.

They do not fake gate closure. Missing credentials/URLs return PENDING/FAILED receipts.

Commands:

```bash
python -m acadiar live-tools --registry
python -m acadiar live-tools --stress
python -m acadiar live-tools --satellite-celestrak
python -m acadiar live-tools --satellite-gibs
python -m acadiar live-tools --traffic-api URL
python -m acadiar live-tools --camera-image URL
python -m acadiar live-tools --provider-heartbeat
python -m acadiar live-tools --deployment-validate
python -m acadiar live-tools --gpu-detect
python -m acadiar live-tools --k8s-validate
python -m acadiar live-tools --llm "prompt"
python -m acadiar live-tools --embed "text"
python -m acadiar live-tools --qdrant-health
```
