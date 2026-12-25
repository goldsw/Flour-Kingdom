from __future__ import annotations

from pathlib import Path
from typing import Callable

import pygame

from engine.core.component import Behaviour
from engine.core.game_obj import GameObj
from engine.core.types import GameObjectTag
from game.assets.paths import ASSETS_ROOT
from game.components.bullet import Bullet


# 모듈 레벨 캐시: 발사 사운드 로드 및 재생
_bullet_sound: pygame.mixer.Sound | None = None


def _load_bullet_sound() -> pygame.mixer.Sound | None:
    global _bullet_sound
    if _bullet_sound is not None:
        return _bullet_sound
    try:
        sound_path = ASSETS_ROOT / "Sounds" / "bullet_fire.mp3"

        _bullet_sound = pygame.mixer.Sound(str(sound_path))
        return _bullet_sound
    except Exception:
        pass
    return None


class AutoSpreadShooter(Behaviour):

    def __init__(
        self,
        fire_interval: float = 0.12,
        damage: int = 1,
        bullet_speed: float = 500.0,
        bullet_size: tuple[int, int] = (6, 14),
        owner_tag: GameObjectTag = GameObjectTag.PLAYER,
        direction: pygame.Vector2 | None = None,
        spawn_offset: pygame.Vector2 | None = None,
    ) -> None:
        super().__init__()
        self.fire_interval = fire_interval
        self.damage = damage
        self.bullet_speed = bullet_speed
        self.bullet_size = bullet_size
        self.owner_tag = owner_tag
        self.direction = direction or pygame.Vector2(0, -1)
        self.spawn_offset = spawn_offset or pygame.Vector2(0, -20)
        self._cooldown = 0.0
        self._spawn_bullet: Callable[[GameObj], None] | None = None

        self.tag = (
            GameObjectTag.BULLET
            if self.owner_tag == GameObjectTag.PLAYER
            else GameObjectTag.ENEMY_BULLET
        )


    def bind_spawner(self, spawner: Callable[[GameObj], None]) -> None:
        self._spawn_bullet = spawner

    def update(self, dt: float) -> None:
        if self.game_object is None or self._spawn_bullet is None:
            return
        self._cooldown -= dt
        if self._cooldown > 0:
            return
        self._cooldown = self.fire_interval
        pos = self.game_object.transform.world_position + self.spawn_offset

        color = (255, 220, 80) if self.tag == GameObjectTag.BULLET else (255, 100, 100)
        bullet_mid = GameObj(
            name="Bullet",
            tag=self.tag,
            position=pos,
            size=self.bullet_size,
            color=color,
            collider_size=self.bullet_size,
            is_trigger=True,
        )
        bullet_mid.add_component(
            Bullet(
                damage=self.damage,
                speed=self.bullet_speed,
                direction=pygame.Vector2(self.direction),
                owner_tag=self.owner_tag,
            )
        )
        bullet_left = GameObj(
            name="Bullet",
            tag=self.tag,
            position=pos,
            size=self.bullet_size,
            color=color,
            collider_size=self.bullet_size,
            is_trigger=True,
        )
        bullet_left.add_component(
            Bullet(
                damage=self.damage,
                speed=self.bullet_speed,
                direction=pygame.Vector2(self.direction + pygame.Vector2(-0.3, 0)),
                owner_tag=self.owner_tag,
            )
        )
        bullet_right = GameObj(
            name="Bullet",
            tag=self.tag,
            position=pos,
            size=self.bullet_size,
            color=color,
            collider_size=self.bullet_size,
            is_trigger=True,
        )
        bullet_right.add_component(
            Bullet(
                damage=self.damage,
                speed=self.bullet_speed,
                direction=pygame.Vector2(self.direction + pygame.Vector2(0.3, 0)),
                owner_tag=self.owner_tag,
            )
        )

        # 각 발사체 스폰 직전에 사운드 재생
        try:
            snd = _load_bullet_sound()
            if snd:
                snd.set_volume(0.7)
                snd.play()
        except Exception:
            pass
        self._spawn_bullet(bullet_mid)


        self._spawn_bullet(bullet_left)


        self._spawn_bullet(bullet_right)
