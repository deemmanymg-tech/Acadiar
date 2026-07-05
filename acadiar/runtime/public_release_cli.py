from __future__ import annotations

import argparse
import json
from pathlib import Path

from .public_release import audit_public_release


def _load(path: str | None) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8")) if path else {}


def main() -> int:
    p = argparse.ArgumentParser(description="Audit ACADIAR public release readiness.")
    p.add_argument("--saas-artifacts")
    p.add_argument("--external-evidence")
    p.add_argument("--provider-credentials-supplied", action="store_true")
    p.add_argument("--live-provider-calls-verified", action="store_true")
    p.add_argument("--deployment-validated", action="store_true")
    args = p.parse_args()
    audit = audit_public_release(
        _load(args.saas_artifacts),
        _load(args.external_evidence),
        provider_credentials_supplied=args.provider_credentials_supplied,
        live_provider_calls_verified=args.live_provider_calls_verified,
        production_deployment_validated=args.deployment_validated,
    )
    print(json.dumps(audit.to_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
