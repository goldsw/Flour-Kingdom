import pygame

from engine.core.component import Behaviour
from engine.core.types import GameObjectTag


class Bullet(Behaviour):
    """총알 이동·데미지·소유 태그. Collider만으로는 알 수 없는 정보."""

    def __init__(
        self,
        damage: int = 1,
        speed: float = 400.0,
        direction: pygame.Vector2 | None = None,
        owner_tag: GameObjectTag = GameObjectTag.PLAYER,
    ) -> None:
        super().__init__()
        self.damage = damage
        self.speed = speed
        self.direction = direction or pygame.Vector2(0, -1)
        self.owner_tag = owner_tag
        self.lifetime = 5.0

    def update(self, dt: float) -> None:
        if self.game_object is None:
            return
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.game_object.destroy()
            return
        move = self.direction.normalize() * self.speed * dt
        self.game_object.transform.translate(move)
