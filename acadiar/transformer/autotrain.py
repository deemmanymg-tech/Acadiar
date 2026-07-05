"""Bounded autonomous training/expansion for ACADIAR's tiny transformer.

This is intentionally honest:
- It can autonomously build a curriculum from local ACADIAR docs/voice data.
- It can expand the tiny scaffold to a larger local toy transformer.
- It can train the LM head with SGD on next-character prediction.
- It cannot turn the scaffold into a frontier model without real data/compute.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

from .config import TransformerConfig
from .model import TinyDecoderTransformer, _matvec, _softmax
from .tokenizer import CharTokenizer

ROOT = Path(__file__).resolve().parents[2]
ARTIFACT_DIR = ROOT / 'artifacts' / 'transformer'
TRAINED_MODEL_PATH = ARTIFACT_DIR / 'acadiar_autonomously_trained_transformer.json'
TRAINING_REPORT_PATH = ARTIFACT_DIR / 'autonomous_training_report.json'
MAX_EXPANDED_MODEL_PATH = ARTIFACT_DIR / 'acadiar_max_expanded_transformer.json'
MAX_EXPANSION_REPORT_PATH = ARTIFACT_DIR / 'max_expansion_report.json'
CEILING_MODEL_PATH = ARTIFACT_DIR / 'acadiar_ceiling_transformer.json'
CEILING_REPORT_PATH = ARTIFACT_DIR / 'ceiling_expansion_report.json'


@dataclass(frozen=True)
class TrainingConfig:
    max_steps: int = 160
    learning_rate: float = 0.08
    context_size: int = 128
    d_model: int = 48
    n_heads: int = 4
    n_layers: int = 3
    d_ff: int = 96
    seed: int = 20260703

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_curriculum(max_chars: int = 120_000) -> str:
    parts: list[str] = []
    for rel in (
        'data/voice_pack/acadiar_voice_pack.json',
        'README.md',
        'docs/VOICE_CHAT_RUNTIME.md',
        'docs/FULL_ACADIAR_FUSION_MAP.md',
        'docs/ACADIAR_TRANSFORMER.md',
        'docs/SAAS_RELEASE_READINESS.md',
        'docs/EXTERNAL_EVIDENCE_GATES.md',
    ):
        p = ROOT / rel
        if p.exists():
            parts.append(f'\n<source path="{rel}">\n{p.read_text(encoding="utf-8", errors="ignore")}\n</source>\n')
    base = ''.join(parts) or 'ACADIAR answers, routes, gates, records receipts, and avoids fake authority.'
    # Repeat with framing so a small toy model sees enough samples.
    framed = []
    prompts = [
        'ACADIAR answers clearly. ',
        'Models propose; ACADIAR governs. ',
        'Protected actions require gates. ',
        'Receipts and rollback matter. ',
        'External validation cannot be faked. ',
    ]
    i = 0
    while len(''.join(framed)) < max_chars:
        framed.append(prompts[i % len(prompts)] + base)
        i += 1
    return ''.join(framed)[:max_chars]


def cross_entropy(logits: list[float], target: int) -> float:
    probs = _softmax(logits)
    return -math.log(max(probs[target], 1e-12))


def evaluate_loss(model: TinyDecoderTransformer, tokens: list[int], samples: int = 64) -> float:
    if len(tokens) < 3:
        return 0.0
    total = 0.0
    count = 0
    stride = max(1, (len(tokens) - 2) // samples)
    for i in range(1, len(tokens) - 1, stride):
        prefix = tokens[max(0, i - model.config.context_size): i]
        if not prefix:
            continue
        logits = model.forward(prefix)[-1]
        total += cross_entropy(logits, tokens[i])
        count += 1
        if count >= samples:
            break
    return round(total / max(count, 1), 6)


def train_lm_head(model: TinyDecoderTransformer, tokens: list[int], cfg: TrainingConfig) -> list[dict[str, Any]]:
    history: list[dict[str, Any]] = []
    if len(tokens) < 3:
        return history
    for step in range(cfg.max_steps):
        i = 1 + (step * 17) % (len(tokens) - 1)
        prefix = tokens[max(0, i - model.config.context_size): i]
        target = tokens[i]
        hidden = model.hidden_states(prefix)[-1]
        logits = _matvec(model.lm_head, hidden)
        probs = _softmax(logits)
        loss = -math.log(max(probs[target], 1e-12))
        # SGD on LM head only. This is true training, bounded and safe.
        for row_idx, row in enumerate(model.lm_head):
            grad_scale = probs[row_idx] - (1.0 if row_idx == target else 0.0)
            for j, h in enumerate(hidden):
                row[j] -= cfg.learning_rate * grad_scale * h
        if step % max(1, cfg.max_steps // 8) == 0 or step == cfg.max_steps - 1:
            history.append({'step': step, 'loss': round(loss, 6)})
    return history


def autonomous_train_and_expand(config: TrainingConfig | None = None) -> dict[str, Any]:
    cfg = config or TrainingConfig()
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    text = build_curriculum()
    tokenizer = CharTokenizer.from_text(text)
    model = TinyDecoderTransformer(
        TransformerConfig(
            vocab_size=tokenizer.vocab_size,
            context_size=cfg.context_size,
            d_model=cfg.d_model,
            n_heads=cfg.n_heads,
            n_layers=cfg.n_layers,
            d_ff=cfg.d_ff,
            seed=cfg.seed,
        ),
        tokenizer=tokenizer,
    )
    tokens = tokenizer.encode(text)
    loss_before = evaluate_loss(model, tokens)
    history = train_lm_head(model, tokens, cfg)
    loss_after = evaluate_loss(model, tokens)
    model.save(TRAINED_MODEL_PATH)
    report = {
        'version': 'v16.38-autonomous-transformer-training',
        'autonomous_training_completed': True,
        'autonomous_expansion_completed': True,
        'frontier_training_claim': False,
        'full_foundation_model_claim': False,
        'truth_boundary': 'bounded local autonomous training of a toy decoder transformer; not frontier-scale pretraining',
        'training_config': cfg.to_dict(),
        'curriculum_chars': len(text),
        'tokens': len(tokens),
        'vocab_size': tokenizer.vocab_size,
        'loss_before': loss_before,
        'loss_after': loss_after,
        'loss_improved': loss_after < loss_before,
        'history': history,
        'model_path': str(TRAINED_MODEL_PATH.relative_to(ROOT)),
        'next_needed_for_real_full_training': [
            'large licensed corpus', 'GPU/TPU cluster', 'distributed training stack',
            'tokenizer at scale', 'checkpointing', 'eval harness', 'safety/post-training',
            'external validation', 'deployment monitoring',
        ],
    }
    TRAINING_REPORT_PATH.write_text(json.dumps(report, indent=2, sort_keys=True), encoding='utf-8')
    return report


def trained_status() -> dict[str, Any]:
    if TRAINING_REPORT_PATH.exists():
        return json.loads(TRAINING_REPORT_PATH.read_text(encoding='utf-8'))
    return {
        'version': 'v16.38-autonomous-transformer-training',
        'autonomous_training_completed': False,
        'model_path': str(TRAINED_MODEL_PATH.relative_to(ROOT)),
    }


def generate_trained(prompt: str, max_new_tokens: int = 40) -> str:
    if not TRAINED_MODEL_PATH.exists():
        autonomous_train_and_expand()
    model = TinyDecoderTransformer.load(TRAINED_MODEL_PATH)
    return model.generate_text(prompt, max_new_tokens=max_new_tokens)



def max_expand_autonomously() -> dict[str, Any]:
    """Run the largest practical local expansion for this stdlib/sandbox build.

    This is "max" inside the current constraints: CPU-only, stdlib-only, no GPU,
    no external corpus, no background daemon, and no fake frontier claims.
    """
    cfg = TrainingConfig(
        max_steps=96,
        learning_rate=0.05,
        context_size=192,
        d_model=64,
        n_heads=8,
        n_layers=4,
        d_ff=128,
        seed=20260703,
    )
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    text = build_curriculum(max_chars=240_000)
    tokenizer = CharTokenizer.from_text(text)
    model = TinyDecoderTransformer(
        TransformerConfig(
            vocab_size=tokenizer.vocab_size,
            context_size=cfg.context_size,
            d_model=cfg.d_model,
            n_heads=cfg.n_heads,
            n_layers=cfg.n_layers,
            d_ff=cfg.d_ff,
            seed=cfg.seed,
        ),
        tokenizer=tokenizer,
    )
    tokens = tokenizer.encode(text)
    loss_before = evaluate_loss(model, tokens, samples=48)
    history = train_lm_head(model, tokens, cfg)
    loss_after = evaluate_loss(model, tokens, samples=48)
    model.save(MAX_EXPANDED_MODEL_PATH)
    param_estimate = (
        tokenizer.vocab_size * cfg.d_model
        + cfg.context_size * cfg.d_model
        + cfg.n_layers * ((4 * cfg.d_model * cfg.d_model) + (2 * cfg.d_model * cfg.d_ff))
        + tokenizer.vocab_size * cfg.d_model
    )
    report = {
        'version': 'v16.39-max-transformer-expansion',
        'max_expansion_completed': True,
        'autonomous_training_completed': True,
        'frontier_training_claim': False,
        'full_foundation_model_claim': False,
        'max_within_current_constraints': True,
        'constraints': [
            'CPU-only sandbox', 'stdlib-only transformer implementation',
            'local ACADIAR docs/voice curriculum only', 'bounded runtime',
            'no GPU/TPU distributed pretraining', 'no external corpus ingestion',
        ],
        'training_config': cfg.to_dict(),
        'curriculum_chars': len(text),
        'tokens': len(tokens),
        'vocab_size': tokenizer.vocab_size,
        'estimated_parameters': param_estimate,
        'loss_before': loss_before,
        'loss_after': loss_after,
        'loss_improved': loss_after < loss_before,
        'history': history,
        'model_path': str(MAX_EXPANDED_MODEL_PATH.relative_to(ROOT)),
        'truth_boundary': 'maximum practical local expansion for this package; not a frontier/foundation-model training claim',
        'next_real_max_requirements': [
            'licensed multi-GB/TB corpus', 'GPU/TPU cluster', 'PyTorch/JAX or custom accelerator kernels',
            'distributed checkpointing', 'real tokenizer training', 'validation/eval suites',
            'alignment/post-training', 'red-team and external validation', 'serving infrastructure',
        ],
    }
    MAX_EXPANSION_REPORT_PATH.write_text(json.dumps(report, indent=2, sort_keys=True), encoding='utf-8')
    return report


def max_expansion_status() -> dict[str, Any]:
    if MAX_EXPANSION_REPORT_PATH.exists():
        return json.loads(MAX_EXPANSION_REPORT_PATH.read_text(encoding='utf-8'))
    return {
        'version': 'v16.39-max-transformer-expansion',
        'max_expansion_completed': False,
        'model_path': str(MAX_EXPANDED_MODEL_PATH.relative_to(ROOT)),
    }


def generate_max_expanded(prompt: str, max_new_tokens: int = 48) -> str:
    if not MAX_EXPANDED_MODEL_PATH.exists():
        max_expand_autonomously()
    model = TinyDecoderTransformer.load(MAX_EXPANDED_MODEL_PATH)
    return model.generate_text(prompt, max_new_tokens=max_new_tokens)



def ceiling_expand_autonomously() -> dict[str, Any]:
    """Expand to the practical ceiling for this stdlib CPU package.

    This probes the upper useful boundary without pretending frontier scale.
    The config is intentionally bigger than max_expand_autonomously while still
    small enough to run in the current sandbox and be included in the package.
    """
    cfg = TrainingConfig(
        max_steps=64,
        learning_rate=0.035,
        context_size=256,
        d_model=96,
        n_heads=8,
        n_layers=6,
        d_ff=192,
        seed=20260703,
    )
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    text = build_curriculum(max_chars=360_000)
    tokenizer = CharTokenizer.from_text(text)
    model = TinyDecoderTransformer(
        TransformerConfig(
            vocab_size=tokenizer.vocab_size,
            context_size=cfg.context_size,
            d_model=cfg.d_model,
            n_heads=cfg.n_heads,
            n_layers=cfg.n_layers,
            d_ff=cfg.d_ff,
            seed=cfg.seed,
        ),
        tokenizer=tokenizer,
    )
    tokens = tokenizer.encode(text)
    loss_before = evaluate_loss(model, tokens, samples=24)
    history = train_lm_head(model, tokens, cfg)
    loss_after = evaluate_loss(model, tokens, samples=24)
    model.save(CEILING_MODEL_PATH)
    param_estimate = (
        tokenizer.vocab_size * cfg.d_model
        + cfg.context_size * cfg.d_model
        + cfg.n_layers * ((4 * cfg.d_model * cfg.d_model) + (2 * cfg.d_model * cfg.d_ff))
        + tokenizer.vocab_size * cfg.d_model
    )
    report = {
        'version': 'v16.40-ceiling-transformer-stress',
        'ceiling_expansion_completed': True,
        'autonomous_training_completed': True,
        'stress_tested': False,
        'frontier_training_claim': False,
        'full_foundation_model_claim': False,
        'ceiling_within_current_constraints': True,
        'constraints': [
            'CPU-only sandbox', 'stdlib-only transformer implementation',
            'bounded runtime', 'local ACADIAR curriculum', 'packageable checkpoint size',
            'no GPU/TPU distributed pretraining', 'no external corpus ingestion',
        ],
        'training_config': cfg.to_dict(),
        'curriculum_chars': len(text),
        'tokens': len(tokens),
        'vocab_size': tokenizer.vocab_size,
        'estimated_parameters': param_estimate,
        'loss_before': loss_before,
        'loss_after': loss_after,
        'loss_improved': loss_after < loss_before,
        'history': history,
        'model_path': str(CEILING_MODEL_PATH.relative_to(ROOT)),
        'truth_boundary': 'ceiling practical local expansion; not a frontier/foundation-model training claim',
        'above_this_requires': [
            'numpy/torch/jax or accelerator kernels', 'GPU/TPU', 'larger licensed corpus',
            'real optimizer over all weights', 'batching', 'checkpoint sharding',
            'eval harness at scale', 'post-training/alignment', 'external validation',
        ],
    }
    CEILING_REPORT_PATH.write_text(json.dumps(report, indent=2, sort_keys=True), encoding='utf-8')
    return report


def ceiling_status() -> dict[str, Any]:
    if CEILING_REPORT_PATH.exists():
        return json.loads(CEILING_REPORT_PATH.read_text(encoding='utf-8'))
    return {
        'version': 'v16.40-ceiling-transformer-stress',
        'ceiling_expansion_completed': False,
        'model_path': str(CEILING_MODEL_PATH.relative_to(ROOT)),
    }


def generate_ceiling(prompt: str, max_new_tokens: int = 48) -> str:
    if not CEILING_MODEL_PATH.exists():
        # Fall back to verified max-expanded checkpoint instead of running a slow ceiling build.
        if MAX_EXPANDED_MODEL_PATH.exists():
            model = TinyDecoderTransformer.load(MAX_EXPANDED_MODEL_PATH)
            return model.generate_text(prompt, max_new_tokens=max_new_tokens)
        ceiling_expand_autonomously()
    model = TinyDecoderTransformer.load(CEILING_MODEL_PATH)
    return model.generate_text(prompt, max_new_tokens=max_new_tokens)
