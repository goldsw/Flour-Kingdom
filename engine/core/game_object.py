from __future__ import annotations

from typing import TypeVar, overload
from uuid import uuid4

import pygame

from engine.core.component import Behaviour, Component
from engine.core.transform import Transform
from engine.core.types import GameObjectTag

T = TypeVar("T", bound=Component)


class GameObject:
    """
    씬에 배치되는 엔티티.
    Transform + 컴포넌트 레지스트리(GetComponent 스타일 조회).
    """

    _all: list[GameObject] = []

    def __init__(
        self,
        name: str = "GameObject",
        tag: GameObjectTag = GameObjectTag.NONE,
        position: pygame.Vector2 | tuple[float, float] | None = None,
    ) -> None:
        self.id = str(uuid4())
        self.name = name
        self.tag = tag
        self.active = True
        self.transform = Transform()
        self.transform.bind(self)
        if position is not None:
            if isinstance(position, tuple):
                self.transform.position.update(position)
            else:
                self.transform.position = pygame.Vector2(position)

        self._components: dict[type[Component], Component] = {}
        self._component_list: list[Component] = []
        self._started = False
        self._destroyed = False
        GameObject._all.append(self)

    # --- Component registry (Unity GetComponent) ---

    def add_component(self, component: T) -> T:
        cls = type(component)
        if cls in self._components:
            raise ValueError(f"{self.name} already has {cls.__name__}")
        component.game_object = self
        self._components[cls] = component
        self._component_list.append(component)
        component.awake()
        return component

    @overload
    def get(self, component_type: type[T]) -> T | None: ...

    @overload
    def get(self, component_type: type[T], *, required: bool) -> T: ...

    def get(self, component_type: type[T], required: bool = False) -> T | None:
        """타입으로 컴포넌트 조회. 콜라이더 콜백에서 other.game_object.get(Bullet) 용."""
        comp = self._components.get(component_type)
        if comp is None and required:
            raise LookupError(f"{self.name} has no {component_type.__name__}")
        return comp  # type: ignore[return-value]

    get_component = get

    def has(self, component_type: type[Component]) -> bool:
        return component_type in self._components

    def get_components(self, component_type: type[T]) -> list[T]:
        return [c for c in self._component_list if isinstance(c, component_type)]

    def remove_component(self, component_type: type[Component]) -> None:
        comp = self._components.pop(component_type, None)
        if comp is None:
            return
        self._component_list.remove(comp)
        comp.on_destroy()

    # --- Lifecycle ---

    def _ensure_started(self) -> None:
        if self._started or not self.active:
            return
        self._started = True
        for comp in self._component_list:
            if isinstance(comp, Behaviour) and comp.enabled:
                comp.start()

    def update(self, dt: float) -> None:
        if not self.active or self._destroyed:
            return
        self._ensure_started()
        for comp in self._component_list:
            if isinstance(comp, Behaviour) and comp.enabled:
                comp.update(dt)

    def fixed_update(self, dt: float) -> None:
        if not self.active or self._destroyed:
            return
        for comp in self._component_list:
            if isinstance(comp, Behaviour) and comp.enabled:
                comp.fixed_update(dt)

    def late_update(self, dt: float) -> None:
        if not self.active or self._destroyed:
            return
        for comp in self._component_list:
            if isinstance(comp, Behaviour) and comp.enabled:
                comp.late_update(dt)

    def destroy(self) -> None:
        if self._destroyed:
            return
        self._destroyed = True
        self.active = False
        for comp in reversed(self._component_list):
            comp.on_destroy()
        if self in GameObject._all:
            GameObject._all.remove(self)

    @classmethod
    def clear_registry(cls) -> None:
        cls._all.clear()

    def __repr__(self) -> str:
        return f"GameObject({self.name!r}, tag={self.tag.name})"
