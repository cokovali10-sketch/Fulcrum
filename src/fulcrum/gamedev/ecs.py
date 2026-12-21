"""Lightweight Entity Component System (ECS) toolkit for game prototypes."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Iterator, Type, TypeVar

T = TypeVar("T")


class World:
    """Minimal, fast ECS World supporting entity lifecycle and component queries."""

    def __init__(self) -> None:
        self._next_id = 1
        self._alive: set[int] = set()
        self._components: dict[type, dict[int, Any]] = defaultdict(dict)

    def create_entity(self) -> int:
        eid = self._next_id
        self._next_id += 1
        self._alive.add(eid)
        return eid

    def destroy_entity(self, eid: int) -> None:
        self._alive.discard(eid)
        for store in self._components.values():
            store.pop(eid, None)

    def add_component(self, eid: int, component: Any) -> None:
        if eid not in self._alive:
            raise KeyError(f"Entity {eid} is not alive")
        self._components[type(component)][eid] = component

    def get_component(self, eid: int, comp_type: Type[T]) -> T | None:
        return self._components[comp_type].get(eid)

    def query(self, *comp_types: Type[Any]) -> Iterator[tuple[int, tuple[Any, ...]]]:
        if not comp_types:
            return
        stores = [self._components[ct] for ct in comp_types]
        common_ids = set(stores[0].keys())
        for s in stores[1:]:
            common_ids &= s.keys()
        for eid in sorted(common_ids):
            if eid in self._alive:
                yield eid, tuple(s[eid] for s in stores)
