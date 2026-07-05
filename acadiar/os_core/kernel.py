from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Callable

from .event_bus import EventBus


@dataclass(frozen=True)
class ServiceDescriptor:
    name: str
    lazy: bool
    loaded: bool
    capabilities: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ServiceRegistry:
    """Lazy plugin/service registry. Unused plugins are never initialized."""

    def __init__(self) -> None:
        self._factories: dict[str, Callable[[], Any]] = {}
        self._instances: dict[str, Any] = {}
        self._capabilities: dict[str, tuple[str, ...]] = {}

    def register_lazy(self, name: str, factory: Callable[[], Any], *, capabilities: tuple[str, ...] = ()) -> None:
        self._factories[name] = factory
        self._capabilities[name] = capabilities

    def get(self, name: str) -> Any:
        if name not in self._instances:
            if name not in self._factories:
                raise KeyError(name)
            self._instances[name] = self._factories[name]()
        return self._instances[name]

    def descriptors(self) -> list[dict[str, Any]]:
        names = sorted(set(self._factories) | set(self._instances))
        return [ServiceDescriptor(name=n, lazy=True, loaded=n in self._instances, capabilities=self._capabilities.get(n, ())).to_dict() for n in names]


class LifecycleManager:
    def __init__(self, event_bus: EventBus) -> None:
        self.event_bus = event_bus
        self.started = False

    def start(self) -> None:
        self.started = True
        self.event_bus.publish('kernel.started', {'started': True})

    def stop(self) -> None:
        self.event_bus.publish('kernel.stopped', {'started': False})
        self.started = False


class AcadiarKernel:
    """Event-driven micro-kernel: bus + service registry + lifecycle only."""

    def __init__(self) -> None:
        self.event_bus = EventBus()
        self.services = ServiceRegistry()
        self.lifecycle = LifecycleManager(self.event_bus)

    def state(self) -> dict[str, Any]:
        return {
            'kernel': 'acadiar-micro-kernel',
            'stateful_core': ['EventBus', 'ServiceRegistry', 'LifecycleManager'],
            'services': self.services.descriptors(),
            'recent_events': self.event_bus.recent(10),
        }
