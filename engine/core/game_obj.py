"""
GameObj — Transform + Texture + Collider가 기본으로 붙은 GameObject 팩토리.
"""

from __future__ import annotations

import pygame

from engine.collision.collider import Collider
from engine.core.game_object import GameObject
from engine.core.types import GameObjectTag
from engine.rendering.texture import Texture


class GameObj(GameObject):
    """렌더·충돌이 필요한 대부분의 엔티티용 베이스."""

    def __init__(
        self,
        name: str = "GameObj",
        tag: GameObjectTag = GameObjectTag.NONE,
        position: pygame.Vector2 | tuple[float, float] | None = None,
        size: tuple[int, int] = (32, 32),
        color: tuple[int, int, int] = (200, 200, 200),
        image_path: str | None = None,
        collider_size: pygame.Vector2 | tuple[float, float] | None = None,
        is_trigger: bool = False,
    ) -> None:
        super().__init__(name=name, tag=tag, position=position)
        self.texture = Texture(
            image_path=image_path,
            color=color,
            size=size,
        )
        self.add_component(self.texture)
        c_size = collider_size or size
        self.collider = Collider(
            size=c_size,
            is_trigger=is_trigger,
            layer=Collider.default_layer_for_tag(tag),
        )
        self.add_component(self.collider)
