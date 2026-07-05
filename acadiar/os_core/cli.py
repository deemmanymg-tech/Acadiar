from __future__ import annotations

import argparse
import json
from pathlib import Path

from .pipeline import ExecutionPipeline, PipelineRequest

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / 'artifacts'


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description='ACADIAR OS optimized execution pipeline')
    p.add_argument('prompt', nargs='?', default='Verify ACADIAR OS optimization contract')
    p.add_argument('--token-budget', type=int, default=384)
    p.add_argument('--state', action='store_true', help='Emit optimized OS architecture state only')
    p.add_argument('--control-plane-state', action='store_true', help='Emit single-control-plane state receipt')
    p.add_argument('--compact-evidence', action='store_true', help='Compact legacy reversal micro-files into EventLedger')
    args = p.parse_args(argv)
    pipe = ExecutionPipeline(memory_path=ARTIFACTS / 'acadiar_os_memory_graph.json')
    pipe.seed_memory([
        'ACADIAR uses one unified Memory Graph for episodic, semantic, persistent, and working-set views.',
        'The Token Engine is a singleton with cached encode/decode and batch vectorization.',
        'The Mini-Lab defaults to GalacticConsensusEngine and synthesis-backed evidence gates.',
        'E07 and E08 remain pending until real operator-bound evidence is supplied.',
    ])
    try:
        if args.compact_evidence:
            from .control_plane import compact_legacy_evidence
            out = compact_legacy_evidence()
        elif args.control_plane_state:
            from .control_plane import AcadiarControlPlane
            out = AcadiarControlPlane().emit_system_state()
        elif args.state:
            out = {
                'version': ExecutionPipeline.VERSION,
                'architecture': 'ACADIAR_OS_OPTIMIZED_STAGE_1_3',
                'kernel': pipe.kernel.state(),
                'model_registry': pipe.registry.indexes(),
                'token_engine': pipe.token_engine.cache_stats(),
                'memory_layers': {layer: len(pipe.memory.records(layer=layer)) for layer in sorted(pipe.memory.LAYERS)},
                'contract': {
                    'single_memory_graph': True,
                    'single_token_engine': True,
                    'pipelined_inference': True,
                    'async_memory_writes': True,
                    'indexed_model_registry': True,
                    'weighted_vector_context': True,
                    'event_driven_micro_kernel': True,
                    'lazy_plugins': True,
                },
            }
        else:
            out = pipe.run(PipelineRequest(text=args.prompt, token_budget=args.token_budget)).to_dict()
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        (ARTIFACTS / 'ACADIAR_OS_OPTIMIZATION_STATE.json').write_text(json.dumps(out, indent=2, sort_keys=True), encoding='utf-8')
        print(json.dumps(out, indent=2, sort_keys=True))
        return 0
    finally:
        pipe.shutdown()


if __name__ == '__main__':
    raise SystemExit(main())
