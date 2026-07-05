from __future__ import annotations

import json

from acadiar.runtime.valuation_report import acadiar_power_skills_valuation


if __name__ == "__main__":
    print(json.dumps(acadiar_power_skills_valuation("."), indent=2))
