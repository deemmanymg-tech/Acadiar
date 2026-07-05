from __future__ import annotations

import argparse
import json
from pathlib import Path

from .public_usage_gap_closure import audit_public_usage_gap_closure


def _load_json(path: str | None) -> dict:
    if not path:
        return {}
    return json.loads(Path(path).read_text(encoding='utf-8'))


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description='Audit ACADIAR public-usage gap closure.')
    p.add_argument('--saas-artifacts')
    p.add_argument('--external-evidence')
    p.add_argument('--provider-credentials-supplied', action='store_true')
    p.add_argument('--live-provider-calls-verified', action='store_true')
    p.add_argument('--production-deployment-validated', action='store_true')
    args = p.parse_args(argv)
    audit = audit_public_usage_gap_closure(
        _load_json(args.saas_artifacts),
        _load_json(args.external_evidence),
        provider_credentials_supplied=args.provider_credentials_supplied,
        live_provider_calls_verified=args.live_provider_calls_verified,
        production_deployment_validated=args.production_deployment_validated,
    )
    print(json.dumps(audit.to_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
