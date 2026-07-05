from __future__ import annotations

import json

from acadiar.runtime.deep_audit import audit_repo, bottleneck_breakthrough_plan


if __name__ == "__main__":
    print(json.dumps({"audit": audit_repo("."), "breakthrough_plan": bottleneck_breakthrough_plan()}, indent=2))
