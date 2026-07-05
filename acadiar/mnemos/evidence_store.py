"""COMPAT SHIM (RECONSTRUCTED): legacy Mnemos evidence store.

The original module was authored in a chat thread whose transcript was not
captured in extractable form. This reconstruction satisfies the observed
call-site contract: EvidenceStore().put(kind, payload) -> filesystem path that
exists (tests assert Path(receipt).exists()). Simulation-only, local temp dir.
"""
from __future__ import annotations
import hashlib, json, os, tempfile, time

_ROOT = os.path.join(tempfile.gettempdir(), "acadiar_evidence")

class EvidenceStore:
    def __init__(self, root: str | None = None) -> None:
        self.root = root or _ROOT
        os.makedirs(self.root, exist_ok=True)

    def put(self, kind: str, payload) -> str:
        blob = json.dumps(payload, sort_keys=True, default=str).encode()
        digest = hashlib.sha256(blob + str(time.time_ns()).encode()).hexdigest()[:16]
        path = os.path.join(self.root, f"{kind}_{digest}.json")
        with open(path, "wb") as fh:
            fh.write(blob)
        return path

    def get(self, path: str):
        with open(path) as fh:
            return json.load(fh)
