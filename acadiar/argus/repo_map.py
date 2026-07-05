from pathlib import Path
from acadiar.core.config import AcadiarConfig, ScanMode
from acadiar.aegis.sandbox_boundary import enforce_sandbox


class RepoMap:
    def __init__(self, root: str = ".", config: AcadiarConfig | None = None):
        self.root = Path(root)
        self.config = config or AcadiarConfig()

    def scan(self) -> dict:
        files = [
            str(p.relative_to(self.root))
            for p in self.root.rglob("*")
            if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts
        ]
        network_policy = enforce_sandbox({}, self.config)
        return {
            "root": str(self.root),
            "files": sorted(files),
            "file_count": len(files),
            "scan_mode": self.config.scan_mode.value,
            "external_scan_enabled": self.config.external_scan_enabled,
            "network_policy": network_policy,
        }

    def scan_external_metadata(self, target: str) -> dict:
        """External mode switch point.

        This does not perform network I/O yet. It is the runtime gate that must pass
        before any future DNS/HTTP/git/package-registry adapter can run.
        """
        event = {"external_targeting": True, "http_request": True}
        gate = enforce_sandbox(event, self.config)
        if not gate["allowed"]:
            return {"target": target, "status": "DENIED", "gate": gate}
        return {
            "target": target,
            "status": "NETWORK_APPROVED_STUB",
            "gate": gate,
            "note": "External adapter intentionally not implemented in v0.1.x.",
        }
