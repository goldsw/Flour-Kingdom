from __future__ import annotations

from engine.collision.collider import Collider
from engine.core.types import GameObjectTag
from engine.core.component import Behaviour
from game.components.bullet import Bullet
from game.components.health import Health


class DamageReceiver(Behaviour):
    """
    Collider 콜백에서 상대 GameObject의 Bullet 컴포넌트를 조회해 데미지 처리.
    (Unity GetComponent 패턴 예시)
    """

    def __init__(self, immune_tags: set[GameObjectTag] | None = None) -> None:
        super().__init__()
        self.immune_tags = immune_tags or set()

    def start(self) -> None:
        col = self.game_object.get(Collider) if self.game_object else None
        if col:
            col.on_collision_enter = self._on_enter

    def _on_enter(self, other: Collider) -> None:
        if other.game_object is None or self.game_object is None:
            return
        bullet = other.game_object.get(Bullet)
        if bullet is None:
            return
        if bullet.owner_tag == self.game_object.tag:
            return
        if bullet.owner_tag in self.immune_tags:
            return
        health = self.game_object.get(Health)
        if health is None:
            return
        health.damage(bullet.damage)
        other.game_object.destroy()
        if health.is_dead:
            self.game_object.destroy()
