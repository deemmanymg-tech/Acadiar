#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from acadiar.galactic.e08_compliance_rules import verify_e08_manifest, rollback_drill_schema


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Audit ACADIAR E08 deployment compliance manifest")
    p.add_argument("--target", default="staging")
    p.add_argument("--schema", action="store_true")
    p.add_argument("--allow-mock", action="store_true")
    args = p.parse_args(argv)
    if args.schema:
        print(json.dumps(rollback_drill_schema(), indent=2, sort_keys=True))
        return 0
    receipt = verify_e08_manifest(target=args.target, allow_mock=args.allow_mock)
    print(json.dumps(receipt.to_dict(), indent=2, sort_keys=True))
    return 0 if receipt.status in {"E08_COMPLIANT", "E08_MOCK_REHEARSAL_COMPLIANT_NOT_CLOSED", "E08_PENDING_HEALTH_READINESS_LOGS", "E08_NON_COMPLIANT_ROLLBACK_FAILURE", "E08_NON_COMPLIANT_ROLLBACK_NOT_100_PERCENT"} else 1

if __name__ == "__main__":
    raise SystemExit(main())
