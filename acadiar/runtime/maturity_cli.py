from __future__ import annotations

import json

from acadiar.runtime.maturity import score_acadiar_maturity


if __name__ == "__main__":
    print(json.dumps(score_acadiar_maturity("."), indent=2))
