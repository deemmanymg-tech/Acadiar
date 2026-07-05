"""Audit that ACADIAR's own organs are fused with the model-lane fusion."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .model_fusion import ACADIAR_ORGANS, MODEL_ROLES, WHOLE_ACADIAR_FUSION_STAGES, route_task

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class FullFusionAudit:
    organs_total: int
    organs_present: int
    model_lanes_total: int
    whole_fusion_stages: int
    lost_from_filesystem: list[str]
    previously_underrepresented_in_route: list[str]
    all_present_and_routed: bool
    status: str

    def to_dict(self) -> dict[str, Any]:
        return {
            'organs_total': self.organs_total,
            'organs_present': self.organs_present,
            'model_lanes_total': self.model_lanes_total,
            'whole_fusion_stages': self.whole_fusion_stages,
            'lost_from_filesystem': list(self.lost_from_filesystem),
            'previously_underrepresented_in_route': list(self.previously_underrepresented_in_route),
            'all_present_and_routed': self.all_present_and_routed,
            'status': self.status,
        }


def _exists(path_text: str) -> bool:
    # Multi-path descriptors and globs count if the named root exists.
    first = path_text.split('+', 1)[0].strip()
    if '*' in first:
        return bool(list(ROOT.glob(first)))
    return (ROOT / first).exists()


def audit_full_fusion() -> FullFusionAudit:
    missing = [name for name, spec in ACADIAR_ORGANS.items() if not _exists(spec['path'])]
    route = route_task('full fusion audit')
    routed = set(route.get('acadiar_organs', {}).keys())
    under = [name for name in ACADIAR_ORGANS if name not in routed]
    ok = not missing and not under and len(MODEL_ROLES) >= 8
    return FullFusionAudit(
        organs_total=len(ACADIAR_ORGANS),
        organs_present=len(ACADIAR_ORGANS) - len(missing),
        model_lanes_total=len(MODEL_ROLES),
        whole_fusion_stages=len(WHOLE_ACADIAR_FUSION_STAGES),
        lost_from_filesystem=missing,
        previously_underrepresented_in_route=under,
        all_present_and_routed=ok,
        status='WHOLE_ACADIAR_MODEL_FUSION_READY' if ok else 'WHOLE_ACADIAR_MODEL_FUSION_INCOMPLETE',
    )
