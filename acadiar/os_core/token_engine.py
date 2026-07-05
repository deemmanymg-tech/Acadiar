from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
from threading import Lock
from typing import Iterable


@dataclass(frozen=True)
class TokenBatch:
    texts: list[str]
    token_ids: list[list[int]]
    lengths: list[int]


class TokenEngine:
    """Shared singleton tokenizer service with cached batch encode/decode.

    Stdlib fallback is UTF-8-byte compatible. The public API is BPE/SentencePiece
    compatible so a real backend can be swapped in without adding another token path.
    """

    def __init__(self, *, cache_size: int = 4096) -> None:
        self.cache_size = cache_size
        self._encode_cache: OrderedDict[str, list[int]] = OrderedDict()
        self._decode_cache: OrderedDict[tuple[int, ...], str] = OrderedDict()
        self._lock = Lock()
        self.backend = 'utf8-byte-fallback-bpe-compatible'

    @property
    def vocab_size(self) -> int:
        return 256

    def encode(self, text: str) -> list[int]:
        with self._lock:
            cached = self._encode_cache.get(text)
            if cached is not None:
                self._encode_cache.move_to_end(text)
                return list(cached)
        tokens = list(text.encode('utf-8', errors='replace'))
        with self._lock:
            self._encode_cache[text] = tokens
            self._trim(self._encode_cache)
        return list(tokens)

    def decode(self, tokens: Iterable[int]) -> str:
        key = tuple(int(t) & 0xFF for t in tokens)
        with self._lock:
            cached = self._decode_cache.get(key)
            if cached is not None:
                self._decode_cache.move_to_end(key)
                return cached
        text = bytes(key).decode('utf-8', errors='replace')
        with self._lock:
            self._decode_cache[key] = text
            self._trim(self._decode_cache)
        return text

    def batch_encode(self, texts: list[str]) -> TokenBatch:
        ids = [self.encode(t) for t in texts]
        return TokenBatch(texts=texts, token_ids=ids, lengths=[len(x) for x in ids])

    def pack_to_budget(self, texts: list[str], max_tokens: int) -> tuple[str, int]:
        packed: list[str] = []
        used = 0
        for text in texts:
            n = len(self.encode(text))
            if used + n > max_tokens:
                remaining = max_tokens - used
                if remaining > 0:
                    packed.append(self.decode(self.encode(text)[:remaining]))
                    used = max_tokens
                break
            packed.append(text)
            used += n
        return '\n'.join(packed), used

    def cache_stats(self) -> dict[str, int | str]:
        return {'backend': self.backend, 'encode_cache': len(self._encode_cache), 'decode_cache': len(self._decode_cache)}

    def _trim(self, cache: OrderedDict) -> None:
        while len(cache) > self.cache_size:
            cache.popitem(last=False)


_SINGLETON: TokenEngine | None = None
_SINGLETON_LOCK = Lock()


def get_token_engine() -> TokenEngine:
    global _SINGLETON
    with _SINGLETON_LOCK:
        if _SINGLETON is None:
            _SINGLETON = TokenEngine()
        return _SINGLETON
