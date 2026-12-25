from __future__ import annotations

import random
from dataclasses import dataclass

import pygame

from engine.core.component import Behaviour


@dataclass
class Particle:
    position: pygame.Vector2
    velocity: pygame.Vector2
    life: float
    max_life: float
    size: float
    color: tuple[int, int, int, int]
    gravity: float = 0.0

    @property
    def alive(self) -> bool:
        return self.life > 0

    def update(self, dt: float) -> None:
        self.life -= dt
        self.velocity.y += self.gravity * dt
        self.position += self.velocity * dt

    def draw(self, target: pygame.Surface) -> None:
        alpha = max(0, min(255, int(255 * (self.life / self.max_life))))
        r = max(1, int(self.size))
        s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        c = (*self.color[:3], alpha)
        pygame.draw.circle(s, c, (r, r), r)
        target.blit(s, (int(self.position.x - r), int(self.position.y - r)))


class ParticleEmitter(Behaviour):
    """오브젝트 위치에서 파티클 분사."""

    def __init__(
        self,
        rate: float = 20.0,
        burst_count: int = 0,
        speed_range: tuple[float, float] = (20, 80),
        life_range: tuple[float, float] = (0.3, 0.8),
        size_range: tuple[float, float] = (2, 5),
        color: tuple[int, int, int] = (255, 200, 100),
    ) -> None:
        super().__init__()
        self.rate = rate
        self.burst_count = burst_count
        self.speed_range = speed_range
        self.life_range = life_range
        self.size_range = size_range
        self.color = color
        self._accum = 0.0
        self._system: ParticleSystem | None = None

    def bind_system(self, system: ParticleSystem) -> None:
        self._system = system

    def burst(self, count: int | None = None) -> None:
        if self._system is None or self.game_object is None:
            return
        n = count if count is not None else self.burst_count
        pos = self.game_object.transform.world_position
        for _ in range(n):
            self._system.spawn(self._make_particle(pos))

    def update(self, dt: float) -> None:
        if self._system is None or self.game_object is None or self.rate <= 0:
            return
        self._accum += dt
        interval = 1.0 / self.rate
        pos = self.game_object.transform.world_position
        while self._accum >= interval:
            self._accum -= interval
            self._system.spawn(self._make_particle(pos))

    def _make_particle(self, pos: pygame.Vector2) -> Particle:
        angle = random.uniform(0, 360)
        speed = random.uniform(*self.speed_range)
        rad = pygame.math.Vector2(1, 0).rotate(angle)
        vel = rad * speed
        life = random.uniform(*self.life_range)
        size = random.uniform(*self.size_range)
        return Particle(
            position=pygame.Vector2(pos),
            velocity=vel,
            life=life,
            max_life=life,
            size=size,
            color=(*self.color, 255),
        )


class ParticleSystem(Behaviour):
    """씬 전역 또는 매니저에 붙는 파티클 풀."""

    def __init__(self, max_particles: int = 500) -> None:
        super().__init__()
        self._particles: list[Particle] = []
        self.max_particles = max_particles

    def spawn(self, particle: Particle) -> None:
        if len(self._particles) >= self.max_particles:
            self._particles.pop(0)
        self._particles.append(particle)

    def update(self, dt: float) -> None:
        alive: list[Particle] = []
        for p in self._particles:
            p.update(dt)
            if p.alive:
                alive.append(p)
        self._particles = alive

    def draw(self, target: pygame.Surface) -> None:
        for p in self._particles:
            p.draw(target)

    def clear(self) -> None:
        self._particles.clear()
