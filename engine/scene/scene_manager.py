from __future__ import annotations

import pygame

from engine.scene.scene import Scene


class SceneManager:
    def __init__(self) -> None:
        self._scenes: dict[str, Scene] = {}
        self._current: Scene | None = None
        self._pending: Scene | None = None

    def register(self, scene: Scene) -> None:
        self._scenes[scene.name] = scene

    @property
    def current(self) -> Scene | None:
        return self._current

    def switch(self, name: str) -> None:
        scene = self._scenes.get(name)
        if scene is None:
            raise KeyError(f"Scene not registered: {name}")
        self._pending = scene

    def _apply_pending(self, engine) -> None:
        if self._pending is None:
            return
        if self._current is not None:
            self._current.on_exit()
        self._current = self._pending
        self._pending = None
        self._current.on_enter(engine)

    def handle_event(self, event: pygame.event.Event) -> None:
        if self._current:
            self._current.handle_event(event)

    def update(self, dt: float, engine) -> None:
        self._apply_pending(engine)
        if self._current:
            self._current.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        if self._current:
            self._current.draw(surface)
