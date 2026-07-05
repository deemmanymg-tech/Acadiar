from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .config import TransformerConfig
from .model import TinyDecoderTransformer
from .tokenizer import CharTokenizer

ROOT = Path(__file__).resolve().parents[2]
VOICE_PACK = ROOT / "data" / "voice_pack" / "acadiar_voice_pack.json"
ARTIFACT_DIR = ROOT / "artifacts" / "transformer"
MODEL_PATH = ARTIFACT_DIR / "acadiar_tiny_transformer.json"


def _seed_text() -> str:
    if VOICE_PACK.exists():
        return VOICE_PACK.read_text(encoding="utf-8")
    return "ACADIAR answers clearly, gates actions, records receipts, and never fakes authority."


def build_seed_transformer(path: str | Path = MODEL_PATH) -> dict[str, Any]:
    text = _seed_text()
    tokenizer = CharTokenizer.from_text(text)
    config = TransformerConfig(
        vocab_size=tokenizer.vocab_size,
        context_size=96,
        d_model=32,
        n_heads=4,
        n_layers=2,
        d_ff=64,
        seed=20260703,
    )
    model = TinyDecoderTransformer(config, tokenizer=tokenizer)
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    model.save(path)
    return transformer_status(path)


def transformer_status(path: str | Path = MODEL_PATH) -> dict[str, Any]:
    p = Path(path)
    exists = p.exists()
    data: dict[str, Any] = {
        "version": "v16.37-transformer-scaffold",
        "is_transformer_architecture": True,
        "trained_frontier_model": False,
        "path": str(p.relative_to(ROOT)) if p.exists() and ROOT in p.parents else str(p),
        "exists": exists,
        "truth_boundary": "decoder-only transformer scaffold; not external validation or frontier training",
    }
    if exists:
        model = TinyDecoderTransformer.load(p)
        data.update({
            "vocab_size": model.config.vocab_size,
            "context_size": model.config.context_size,
            "d_model": model.config.d_model,
            "n_heads": model.config.n_heads,
            "n_layers": model.config.n_layers,
            "d_ff": model.config.d_ff,
        })
    return data


def generate_from_seed(prompt: str, max_new_tokens: int = 24) -> str:
    if not MODEL_PATH.exists():
        build_seed_transformer(MODEL_PATH)
    model = TinyDecoderTransformer.load(MODEL_PATH)
    return model.generate_text(prompt, max_new_tokens=max_new_tokens)


from .autotrain import autonomous_train_and_expand, trained_status, generate_trained
