from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Any

from .config import TransformerConfig
from .tokenizer import CharTokenizer

Vector = list[float]
Matrix = list[Vector]


def _zeros(n: int) -> Vector:
    return [0.0] * n


def _dot(a: Vector, b: Vector) -> float:
    return sum(x * y for x, y in zip(a, b))


def _matvec(w: Matrix, x: Vector) -> Vector:
    return [_dot(row, x) for row in w]


def _add(a: Vector, b: Vector) -> Vector:
    return [x + y for x, y in zip(a, b)]


def _softmax(xs: Vector) -> Vector:
    m = max(xs) if xs else 0.0
    exps = [math.exp(x - m) for x in xs]
    s = sum(exps) or 1.0
    return [x / s for x in exps]


def _gelu(x: float) -> float:
    return 0.5 * x * (1.0 + math.tanh(math.sqrt(2.0 / math.pi) * (x + 0.044715 * x**3)))


def _layer_norm(x: Vector, eps: float = 1e-5) -> Vector:
    mean = sum(x) / len(x)
    var = sum((v - mean) ** 2 for v in x) / len(x)
    scale = 1.0 / math.sqrt(var + eps)
    return [(v - mean) * scale for v in x]


class TinyDecoderTransformer:
    """Small decoder-only transformer, stdlib-only.

    This is intentionally tiny so tests and local demos run quickly. It has the
    real transformer pieces: token embeddings, positional embeddings, causal
    self-attention, residuals, layernorm, MLP, and LM logits.
    """

    def __init__(self, config: TransformerConfig, tokenizer: CharTokenizer | None = None) -> None:
        self.config = config
        self.tokenizer = tokenizer
        rng = random.Random(config.seed)
        scale = 1.0 / math.sqrt(config.d_model)
        self.token_embedding: Matrix = [self._rand_vec(rng, config.d_model, scale) for _ in range(config.vocab_size)]
        self.pos_embedding: Matrix = [self._rand_vec(rng, config.d_model, scale) for _ in range(config.context_size)]
        self.layers: list[dict[str, Matrix]] = []
        for _ in range(config.n_layers):
            self.layers.append({
                "wq": self._rand_mat(rng, config.d_model, config.d_model, scale),
                "wk": self._rand_mat(rng, config.d_model, config.d_model, scale),
                "wv": self._rand_mat(rng, config.d_model, config.d_model, scale),
                "wo": self._rand_mat(rng, config.d_model, config.d_model, scale),
                "w1": self._rand_mat(rng, config.d_ff, config.d_model, scale),
                "w2": self._rand_mat(rng, config.d_model, config.d_ff, scale),
            })
        self.lm_head: Matrix = self._rand_mat(rng, config.vocab_size, config.d_model, scale)

    @staticmethod
    def _rand_vec(rng: random.Random, n: int, scale: float) -> Vector:
        return [(rng.random() * 2.0 - 1.0) * scale for _ in range(n)]

    @classmethod
    def _rand_mat(cls, rng: random.Random, rows: int, cols: int, scale: float) -> Matrix:
        return [cls._rand_vec(rng, cols, scale) for _ in range(rows)]

    def _causal_attention(self, xs: Matrix, layer: dict[str, Matrix]) -> Matrix:
        d = self.config.d_model
        qs = [_matvec(layer["wq"], x) for x in xs]
        ks = [_matvec(layer["wk"], x) for x in xs]
        vs = [_matvec(layer["wv"], x) for x in xs]
        outs: Matrix = []
        for i, q in enumerate(qs):
            scores = [_dot(q, ks[j]) / math.sqrt(d) for j in range(i + 1)]
            weights = _softmax(scores)
            out = _zeros(d)
            for weight, v in zip(weights, vs[: i + 1]):
                out = [a + weight * b for a, b in zip(out, v)]
            outs.append(_matvec(layer["wo"], out))
        return outs

    def _mlp(self, x: Vector, layer: dict[str, Matrix]) -> Vector:
        hidden = [_gelu(v) for v in _matvec(layer["w1"], x)]
        return _matvec(layer["w2"], hidden)

    def hidden_states(self, tokens: list[int]) -> Matrix:
        """Return final normalized hidden states before the LM head."""
        if not tokens:
            raise ValueError("tokens must be non-empty")
        tokens = tokens[-self.config.context_size :]
        xs: Matrix = []
        for pos, tok in enumerate(tokens):
            if tok < 0 or tok >= self.config.vocab_size:
                raise ValueError("token out of vocabulary")
            xs.append(_add(self.token_embedding[tok], self.pos_embedding[pos]))
        for layer in self.layers:
            normed = [_layer_norm(x) for x in xs]
            attn = self._causal_attention(normed, layer)
            xs = [_add(x, a) for x, a in zip(xs, attn)]
            normed = [_layer_norm(x) for x in xs]
            mlp = [self._mlp(x, layer) for x in normed]
            xs = [_add(x, m) for x, m in zip(xs, mlp)]
        return [_layer_norm(x) for x in xs]

    def forward(self, tokens: list[int]) -> Matrix:
        return [_matvec(self.lm_head, x) for x in self.hidden_states(tokens)]

    def next_token(self, tokens: list[int]) -> int:
        logits = self.forward(tokens)[-1]
        return max(range(len(logits)), key=lambda i: logits[i])

    def generate_tokens(self, prompt_tokens: list[int], max_new_tokens: int = 32) -> list[int]:
        tokens = list(prompt_tokens)
        for _ in range(max_new_tokens):
            tokens.append(self.next_token(tokens))
        return tokens

    def generate_text(self, prompt: str, max_new_tokens: int = 32) -> str:
        if self.tokenizer is None:
            raise ValueError("generate_text requires a tokenizer")
        tokens = self.tokenizer.encode(prompt)
        return self.tokenizer.decode(self.generate_tokens(tokens, max_new_tokens=max_new_tokens))

    def to_dict(self) -> dict[str, Any]:
        return {
            "config": self.config.to_dict(),
            "tokenizer": self.tokenizer.to_dict() if self.tokenizer else None,
            "weights": {
                "token_embedding": self.token_embedding,
                "pos_embedding": self.pos_embedding,
                "layers": self.layers,
                "lm_head": self.lm_head,
            },
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TinyDecoderTransformer":
        tokenizer = CharTokenizer.from_dict(data["tokenizer"]) if data.get("tokenizer") else None
        model = cls(TransformerConfig.from_dict(data["config"]), tokenizer=tokenizer)
        weights = data["weights"]
        model.token_embedding = weights["token_embedding"]
        model.pos_embedding = weights["pos_embedding"]
        model.layers = weights["layers"]
        model.lm_head = weights["lm_head"]
        return model

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict()), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "TinyDecoderTransformer":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))
