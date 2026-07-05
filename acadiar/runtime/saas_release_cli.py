from __future__ import annotations

import argparse
import json
from pathlib import Path

from .saas_release import audit_saas_release_readiness


def _load_json(path: str | None) -> dict:
    if not path:
        return {}
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit ACADIAR SaaS release readiness.")
    parser.add_argument("--saas-artifacts", help="Path to SaaS artifact manifest JSON")
    parser.add_argument("--external-evidence", help="Path to real external evidence JSON")
    parser.add_argument("--deployment-validated", action="store_true")
    args = parser.parse_args()
    audit = audit_saas_release_readiness(
        _load_json(args.saas_artifacts),
        _load_json(args.external_evidence),
        production_deployment_validated=args.deployment_validated,
    )
    print(json.dumps(audit.to_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
