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
        # If the data has a 'claim' key, use its value as the claim data.
        if 'claim' in data:
            data = [data['claim']]
        else:
            data = [data]
    return [Claim.from_dict(d) for d in data]


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if argv and argv[0] in {"chat-control", "control-chat", "chat-ui"}:
        from .runtime.chat_control_cli import main as chat_control_main
        return chat_control_main(argv[1:])
    if argv and argv[0] == "chat":
        from .runtime.chat_cli import main as chat_main
        return chat_main(argv[1:])
    if argv and argv[0] == "transformer":
        from .transformer.cli import main as transformer_main
        return transformer_main(argv[1:])
    if argv and argv[0] in {"seal", "vacuum-seal"}:
        from .runtime.high_altitude_vacuum_seal_cli import main as seal_main
        return seal_main(argv[1:])
    if argv and argv[0] in {"antigravity", "safe-antigravity"}:
        from .runtime.safe_antigravity_cli import main as antigravity_main
        return antigravity_main(argv[1:])
    if argv and argv[0] in {"suit", "suit-systems"}:
        from .runtime.suit_systems_cli import main as suit_main
        return suit_main(argv[1:])
    if argv and argv[0] in {"programs", "program-vicinity", "system-voice"}:
        from .runtime.program_vicinity_voice_cli import main as program_voice_main
        return program_voice_main(argv[1:])
    if argv and argv[0] in {"adaptive-learning", "learning-gate"}:
        from .runtime.universal_adaptive_learning_cli import main as adaptive_learning_main
        return adaptive_learning_main(argv[1:])
    if argv and argv[0] in {"attachment-blueprint", "attachment-tool-blueprint"}:
        from .runtime.attachment_tool_blueprint_cli import main as attachment_blueprint_main
        return attachment_blueprint_main(argv[1:])
    if argv and argv[0] in {"drone-deploy", "drone", "auto-drone"}:
        from .runtime.drone_deploy_cli import main as drone_main
        return drone_main(argv[1:])
    if argv and argv[0] in {"titan-call", "titans", "guardian-swarm"}:
        from .runtime.titan_call_cli import main as titan_main
        return titan_main(argv[1:])
    if argv and argv[0] in {"public-gaps", "gap-closure", "public-usage-gaps"}:
        from .runtime.public_usage_gap_closure_cli import main as gap_closure_main
        return gap_closure_main(argv[1:])
    if argv and argv[0] in {"external-stress", "hardest-external-stress"}:
        from .runtime.external_stress_gauntlet_cli import main as external_stress_main
        return external_stress_main(argv[1:])
    if argv and argv[0] in {"deep-logic", "system2", "inference-compute"}:
        from .runtime.deep_logic_orchestration_cli import main as deep_logic_main
        return deep_logic_main(argv[1:])
    if argv and argv[0] in {"live-tools", "live", "tools"}:
        from .live.cli import main as live_main
        return live_main(argv[1:])
    if argv and argv[0] in {"os-core", "os", "optimized-os"}:
        from .os_core.cli import main as os_core_main
        return os_core_main(argv[1:])
    if argv and argv[0] in {"mini-lab", "minilab"}:
        from .mini_lab.cli import main as mini_lab_main
        return mini_lab_main(argv[1:])
    if argv and argv[0] in {"galactic", "consensus", "galactic-consensus"}:
        from .galactic.cli import main as galactic_main
        return galactic_main(argv[1:])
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
