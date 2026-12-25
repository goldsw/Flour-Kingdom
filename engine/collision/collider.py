from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import pygame

from engine.core.component import Behaviour
from engine.core.types import GameObjectTag

CollisionCallback = Callable[["Collider"], None]


L_PLAYER = 1 << 0
L_ENEMY = 1 << 1
L_PLAYER_BULLET = 1 << 2
L_ENEMY_BULLET = 1 << 3
L_ITEM = 1 << 4
L_BOSS = 1 << 5

@dataclass
class CollisionLayer:
    """비트마스크 충돌 레이어 (선택적 필터)."""

    myCategory: int = L_PLAYER
    mask: int = 0xFFFF

    def can_collide_with(self, other: CollisionLayer) -> bool:
        return bool(self.myCategory & other.mask) and bool(other.myCategory & self.mask)


class Collider(Behaviour):
    """
    AABB 콜라이더.
    on_enter / on_stay / on_exit — 인자는 상대 Collider 레퍼런스.
    데미지 등은 other.game_object.get(Bullet) 로 조회.
    """

    def __init__(
        self,
        size: pygame.Vector2 | tuple[float, float],
        offset: pygame.Vector2 | tuple[float, float] = (0, 0),
        is_trigger: bool = False,
        layer: CollisionLayer | None = None,
    ) -> None:
        super().__init__()
        self.size = (
            pygame.Vector2(size) if not isinstance(size, pygame.Vector2) else size
        )
        self.offset = (
            pygame.Vector2(offset)
            if not isinstance(offset, pygame.Vector2)
            else offset
        )
        self.is_trigger = is_trigger
        self.layer = layer or CollisionLayer()

        self.on_collision_enter: CollisionCallback | None = None
        self.on_collision_stay: CollisionCallback | None = None
        self.on_collision_exit: CollisionCallback | None = None

        self._active_contacts: set[Collider] = set()

    @property
    def rect(self) -> pygame.Rect:
        assert self.game_object is not None
        center = self.game_object.transform.world_position + self.offset
        w, h = self.size.x * abs(self.game_object.transform.world_scale.x), self.size.y * abs(
            self.game_object.transform.world_scale.y
        )
        return pygame.Rect(0, 0, int(w), int(h)).move(
            int(center.x - w / 2), int(center.y - h / 2)
        )

    def overlaps(self, other: Collider) -> bool:
        if not self.layer.can_collide_with(other.layer):
            return False
        return self.rect.colliderect(other.rect)

    def _invoke_enter(self, other: Collider) -> None:
        if self.on_collision_enter:
            self.on_collision_enter(other)

    def _invoke_stay(self, other: Collider) -> None:
        if self.on_collision_stay:
            self.on_collision_stay(other)

    def _invoke_exit(self, other: Collider) -> None:
        if self.on_collision_exit:
            self.on_collision_exit(other)

    @staticmethod
    def default_layer_for_tag(tag: GameObjectTag) -> CollisionLayer:
        """기획서 태그별 기본 충돌 마스크."""


        table = {
            GameObjectTag.PLAYER: CollisionLayer(
                myCategory=L_PLAYER,
                mask=L_ENEMY | L_ENEMY_BULLET | L_ITEM | L_BOSS
            ),
            GameObjectTag.ENEMY: CollisionLayer(
                myCategory=L_ENEMY,
                mask=L_PLAYER | L_PLAYER_BULLET
            ),
            GameObjectTag.BULLET: CollisionLayer(
                myCategory=L_PLAYER_BULLET,
                mask=L_ENEMY | L_BOSS
            ),
            GameObjectTag.ENEMY_BULLET: CollisionLayer(
                myCategory=L_ENEMY_BULLET,
                mask=L_PLAYER
            ),
            GameObjectTag.BOSS: CollisionLayer(
                myCategory=L_BOSS,
                mask=L_PLAYER | L_PLAYER_BULLET
            ),
            GameObjectTag.ITEM: CollisionLayer(
                myCategory=L_ITEM,
                mask=L_PLAYER
            ),
        }
        return table.get(tag, CollisionLayer())

    def layer_compatible(self, other: Collider) -> bool:
        return self.layer.can_collide_with(other.layer)