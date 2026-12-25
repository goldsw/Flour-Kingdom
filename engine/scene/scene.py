from __future__ import annotations

from abc import ABC, abstractmethod

import pygame

from engine.audio.sound_manager import SoundManager
from engine.collision.physics_world import PhysicsWorld
from engine.core.game_object import GameObject
from engine.particles.particle_system import ParticleSystem


class Scene(ABC):
    def __init__(self, name: str) -> None:
        self.name = name
        self.objects: list[GameObject] = []
        self.physics = PhysicsWorld()
        self.particles: ParticleSystem | None = None
        self.sound: SoundManager | None = None

    def add_object(self, go: GameObject) -> GameObject:
        self.objects.append(go)
        return go

    def remove(self, go: GameObject) -> None:
        if go in self.objects:
            self.objects.remove(go)
        go.destroy()

    def get_by_tag(self, tag) -> list[GameObject]:
        from engine.core.types import GameObjectTag

        if not isinstance(tag, GameObjectTag):
            return []
        return [o for o in self.objects if o.tag == tag and o.active]

    def on_enter(self, engine: "engine.game_engine.GameEngine") -> None:  # noqa: F821
        self.sound = engine.sound
        self.particles = engine.particles

    def on_exit(self) -> None:
        for go in list(self.objects):
            go.destroy()
        self.objects.clear()
        GameObject.clear_registry()

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    @abstractmethod
    def update(self, dt: float) -> None:
        pass

    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None:
        pass

    def _update_objects(self, dt: float) -> None:
        self.objects = [o for o in self.objects if o.active]
        for go in self.objects:
            go.update(dt)
        self.physics.collect_from_scene(self.objects)
        self.physics.step()

    def _draw_objects(self, surface: pygame.Surface) -> None:
        from engine.rendering.texture import Texture

        sorted_objs = sorted(
            self.objects,
            key=lambda o: o.transform.world_position.y,
        )
        for go in sorted_objs:
            if not go.active:
                continue
            tex = go.get(Texture)
            if tex:
                t = go.transform
                tex.draw(surface, t.world_position, t.world_rotation, t.world_scale)
