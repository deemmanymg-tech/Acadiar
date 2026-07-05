"""ACADIAR Transformer.

A tiny stdlib decoder-only transformer scaffold for local experiments. This is
architecture, tokenization, save/load, forward-pass, and generation plumbing —
not a claim that ACADIAR is a trained frontier model.
"""

from .config import TransformerConfig
from .tokenizer import CharTokenizer
from .model import TinyDecoderTransformer
from .runtime import transformer_status, build_seed_transformer, generate_from_seed

__all__ = [
    "TransformerConfig",
    "CharTokenizer",
    "TinyDecoderTransformer",
    "transformer_status",
    "build_seed_transformer",
    "generate_from_seed",
]
