"""CLI entry point: run Acadiar over fixture claims and print a JSON summary.

Usage:
    python -m acadiar            # runs bundled fixtures
    python -m acadiar path.json  # runs a JSON array of claims
"""
from __future__ import annotations

import json
import os
import sys

from .heart.claims import Claim
from .runtime.control_plane import ControlPlane

_FIXTURE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "fixtures")


def _load_claims(path: str) -> list[Claim]:
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if isinstance(data, dict):
        data = [data]
    return [Claim.from_dict(d) for d in data]


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    claims: list[Claim] = []
    if argv:
        claims = _load_claims(argv[0])
    else:
        for name in sorted(os.listdir(_FIXTURE_DIR)):
            if name.endswith(".json"):
                claims.extend(_load_claims(os.path.join(_FIXTURE_DIR, name)))

    cp = ControlPlane()
    try:
        results = cp.run(claims)
    finally:
        cp.shutdown()
    print(json.dumps({"results": results}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
