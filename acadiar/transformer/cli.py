from __future__ import annotations

import argparse
import json

from .runtime import build_seed_transformer, generate_from_seed, transformer_status
from .autotrain import autonomous_train_and_expand, generate_trained, trained_status, TrainingConfig, max_expand_autonomously, max_expansion_status, generate_max_expanded, ceiling_expand_autonomously, ceiling_status, generate_ceiling


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="ACADIAR tiny transformer runtime")
    parser.add_argument("prompt", nargs="*", help="Prompt for generation")
    parser.add_argument("--build", action="store_true", help="Build/save the seed transformer")
    parser.add_argument("--status", action="store_true", help="Show transformer status")
    parser.add_argument("--autotrain", action="store_true", help="Autonomously train and expand the local toy transformer")
    parser.add_argument("--trained-status", action="store_true", help="Show autonomous training report")
    parser.add_argument("--trained-generate", action="store_true", help="Generate from the autonomously trained model")
    parser.add_argument("--max-expand", action="store_true", help="Run max practical local transformer expansion")
    parser.add_argument("--max-status", action="store_true", help="Show max expansion report")
    parser.add_argument("--max-generate", action="store_true", help="Generate from max-expanded model")
    parser.add_argument("--ceiling-expand", action="store_true", help="Run practical ceiling transformer expansion")
    parser.add_argument("--ceiling-status", action="store_true", help="Show ceiling expansion report")
    parser.add_argument("--ceiling-generate", action="store_true", help="Generate from ceiling model")
    parser.add_argument("--steps", type=int, default=160)
    parser.add_argument("--max-new-tokens", type=int, default=24)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.ceiling_expand:
        data = ceiling_expand_autonomously()
        print(json.dumps(data, indent=2, sort_keys=True) if args.json else data)
        return 0
    if args.ceiling_status:
        data = ceiling_status()
        print(json.dumps(data, indent=2, sort_keys=True) if args.json else data)
        return 0
    if args.ceiling_generate:
        print(generate_ceiling(" ".join(args.prompt) or "ACADIAR", max_new_tokens=args.max_new_tokens))
        return 0
    if args.max_expand:
        data = max_expand_autonomously()
        print(json.dumps(data, indent=2, sort_keys=True) if args.json else data)
        return 0
    if args.max_status:
        data = max_expansion_status()
        print(json.dumps(data, indent=2, sort_keys=True) if args.json else data)
        return 0
    if args.max_generate:
        print(generate_max_expanded(" ".join(args.prompt) or "ACADIAR", max_new_tokens=args.max_new_tokens))
        return 0
    if args.autotrain:
        data = autonomous_train_and_expand(TrainingConfig(max_steps=args.steps))
        print(json.dumps(data, indent=2, sort_keys=True) if args.json else data)
        return 0
    if args.trained_status:
        data = trained_status()
        print(json.dumps(data, indent=2, sort_keys=True) if args.json else data)
        return 0
    if args.trained_generate:
        print(generate_trained(" ".join(args.prompt) or "ACADIAR", max_new_tokens=args.max_new_tokens))
        return 0
    if args.build:
        data = build_seed_transformer()
        print(json.dumps(data, indent=2, sort_keys=True) if args.json else data)
        return 0
    if args.status or not args.prompt:
        data = transformer_status()
        print(json.dumps(data, indent=2, sort_keys=True) if args.json else data)
        return 0
    print(generate_from_seed(" ".join(args.prompt), max_new_tokens=args.max_new_tokens))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
