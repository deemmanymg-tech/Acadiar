from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from acadiar.os_core.token_engine import get_token_engine


@dataclass(frozen=True)
class CharTokenizer:
    """Compatibility wrapper over the singleton TokenEngine.

    The old character tokenizer API is preserved for tests/models, but runtime
    tokenization now flows through one shared TokenEngine instance.
    """
    stoi: dict[str, int]
    itos: dict[int, str]
    unk_token: str = '�'

    @classmethod
    def from_text(cls, text: str) -> 'CharTokenizer':
        chars = sorted(set(text + '�'))
        stoi = {ch: i for i, ch in enumerate(chars)}
        itos = {i: ch for ch, i in stoi.items()}
        return cls(stoi=stoi, itos=itos)

    @property
    def vocab_size(self) -> int:
        return len(self.stoi)

    def encode(self, text: str) -> list[int]:
        # Preserve per-model vocab IDs, but warm the shared singleton cache.
        get_token_engine().encode(text)
        unk = self.stoi[self.unk_token]
        return [self.stoi.get(ch, unk) for ch in text]

    def decode(self, tokens: list[int]) -> str:
        text = ''.join(self.itos.get(int(tok), self.unk_token) for tok in tokens)
        get_token_engine().decode(get_token_engine().encode(text))
        return text

    def batch_encode(self, texts: list[str]) -> list[list[int]]:
        get_token_engine().batch_encode(texts)
        return [self.encode(t) for t in texts]

    def to_dict(self) -> dict[str, Any]:
        return {'stoi': self.stoi, 'unk_token': self.unk_token, 'shared_token_engine': True}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> 'CharTokenizer':
        stoi = {str(k): int(v) for k, v in data['stoi'].items()}
        itos = {v: k for k, v in stoi.items()}
        return cls(stoi=stoi, itos=itos, unk_token=data.get('unk_token', '�'))
