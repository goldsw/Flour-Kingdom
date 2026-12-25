from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from engine.core.game_object import GameObject


@dataclass
class Transform:
    """2D 위치·회전·스케일. 부모가 있으면 월드 좌표는 체인으로 계산."""

    position: pygame.Vector2 = field(default_factory=lambda: pygame.Vector2(0, 0))
    rotation: float = 0.0  # degrees
    scale: pygame.Vector2 = field(default_factory=lambda: pygame.Vector2(1, 1))
    parent: Transform | None = None
    _owner: GameObject | None = field(default=None, repr=False, compare=False)

    def bind(self, owner: GameObject) -> None:
        self._owner = owner

    @property
    def world_position(self) -> pygame.Vector2:
        if self.parent is None:
            return pygame.Vector2(self.position)
        parent_pos = self.parent.world_position
        rad = math.radians(self.parent.rotation)
        cos_r, sin_r = math.cos(rad), math.sin(rad)
        local = self.position.elementwise() * self.scale
        rotated = pygame.Vector2(
            local.x * cos_r - local.y * sin_r,
            local.x * sin_r + local.y * cos_r,
        )
        return parent_pos + rotated

    @property
    def world_rotation(self) -> float:
        if self.parent is None:
            return self.rotation
        return self.parent.world_rotation + self.rotation

    @property
    def world_scale(self) -> pygame.Vector2:
        if self.parent is None:
            return pygame.Vector2(self.scale)
        return self.parent.world_scale.elementwise() * self.scale

    def translate(self, delta: pygame.Vector2) -> None:
        self.position += delta

    def look_at(self, target: pygame.Vector2) -> None:
        direction = target - self.world_position
        if direction.length_squared() > 0:
            self.rotation = math.degrees(math.atan2(direction.y, direction.x))
