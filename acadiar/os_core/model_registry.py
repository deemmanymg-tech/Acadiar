from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any


@dataclass(frozen=True)
class ModelDescriptor:
    name: str
    capabilities: tuple[str, ...]
    hardware: tuple[str, ...]
    loaded: bool = False
    metadata: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ModelRegistry:
    """Indexed registry: name, capability, hardware, and load-state indexes."""

    def __init__(self) -> None:
        self._by_name: dict[str, ModelDescriptor] = {}
        self._by_capability: dict[str, set[str]] = {}
        self._by_hardware: dict[str, set[str]] = {}
        self._loaded: set[str] = set()

    def register(self, descriptor: ModelDescriptor) -> None:
        self._by_name[descriptor.name] = descriptor
        for cap in descriptor.capabilities:
            self._by_capability.setdefault(cap, set()).add(descriptor.name)
        for hw in descriptor.hardware:
            self._by_hardware.setdefault(hw, set()).add(descriptor.name)
        if descriptor.loaded:
            self._loaded.add(descriptor.name)
        else:
            self._loaded.discard(descriptor.name)

    def get(self, name: str) -> ModelDescriptor | None:
        return self._by_name.get(name)

    def route(self, *, capability: str, hardware: str | None = None, require_loaded: bool = False) -> ModelDescriptor | None:
        names = set(self._by_capability.get(capability, set()))
        if hardware:
            names &= self._by_hardware.get(hardware, set())
        if require_loaded:
            names &= self._loaded
        if not names:
            return None
        return self._by_name[sorted(names)[0]]

    def mark_loaded(self, name: str, loaded: bool = True) -> None:
        d = self._by_name[name]
        self.register(ModelDescriptor(name=d.name, capabilities=d.capabilities, hardware=d.hardware, loaded=loaded, metadata=d.metadata))

    def indexes(self) -> dict[str, Any]:
        return {
            'name_index_size': len(self._by_name),
            'capability_index': {k: sorted(v) for k, v in self._by_capability.items()},
            'hardware_index': {k: sorted(v) for k, v in self._by_hardware.items()},
            'load_state_cache': sorted(self._loaded),
        }
