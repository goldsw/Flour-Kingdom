from __future__ import annotations

import random

import pygame

from engine.core.game_obj import GameObj
from engine.core.types import GameObjectTag
from engine.scene.scene import Scene
from game.assets.asset_loader import ASSETS_ROOT
from game.components.auto_shooter import AutoShooter
from game.components.auto_spread_shooter import AutoSpreadShooter
from game.components.boss_controller import BossController
from game.components.damage_receiver import DamageReceiver
from game.components.enemy_controller import EnemyController
from game.components.health import Health
from game.components.player_controller import PlayerController

BOSS_KILL_THRESHOLD = 20
_TEXTURES = ASSETS_ROOT / "Textures"


class DemoGameplayScene2(Scene):
    """렌(플레이어) vs 대파 비행기 스타일 적 — 엔진 동작 데모."""

    def __init__(self, screen_size: tuple[int, int], scene_name: str = "gameplay") -> None:
        super().__init__(name=scene_name)
        self.screen_size = screen_size
        self._spawn_timer = 0.0
        self._font: pygame.font.Font | None = None
        self._kill_count = 0
        self._boss_spawned = False
        self._boss_active = False

    def on_enter(self, engine) -> None:
        super().on_enter(engine)
        self._engine = engine
        self._kill_count = 0
        self._boss_spawned = False
        self._boss_active = False
        self._spawn_timer = 0.0
        self._font = pygame.font.SysFont("malgungothic", 18) or pygame.font.SysFont(
            None, 18
        )
        w, h = self.screen_size

        if self.sound:
            self.sound.play_music_key("normal")

        player = GameObj(
            "Ren",
            GameObjectTag.PLAYER,
            position=(w // 2, h - 80),
            size=(36, 36),
            color=(80, 180, 255),
            image_path=str(_TEXTURES / "player.png"),
        )
        player.add_component(Health(max_hp=5))
        player.add_component(DamageReceiver(immune_tags={GameObjectTag.PLAYER}))
        pc = PlayerController()
        pc.set_bounds(self.screen_size)
        player.add_component(pc)
        shooter = AutoShooter(
            fire_interval=0.1,
            damage=1,
            owner_tag=GameObjectTag.PLAYER,
        )
        shooter.bind_spawner(self.add_object)
        player.add_component(shooter)
        self._player = player
        self.add_object(player)

        self._spawn_enemy()

    def _on_enemy_killed(self) -> None:
        if self._boss_spawned:
            return
        self._kill_count += 1
        if self._kill_count >= BOSS_KILL_THRESHOLD:
            self._spawn_boss()

    def _on_boss_killed(self) -> None:
        self._boss_active = False
        if self._engine:
            self._engine.scenes.switch("ending")

    def _spawn_enemy(self) -> None:
        if self._boss_spawned:
            return
        w, _ = self.screen_size
        enemy = GameObj(
            "BreadFighter",
            GameObjectTag.ENEMY,
            position=(random.randint(40, w - 40), -30),
            size=(32, 28),
            color=(165, 42, 42),
            image_path=str(_TEXTURES / "bagette_plain.png"),
        )
        health = Health(max_hp=1)
        health.on_death = self._on_enemy_killed
        enemy.add_component(health)
        enemy.add_component(DamageReceiver(immune_tags={GameObjectTag.ENEMY}))
        enemy.add_component(EnemyController())
        es = AutoShooter(
            fire_interval=1.2,
            damage=1,
            bullet_speed=220,
            owner_tag=GameObjectTag.ENEMY,
            direction=pygame.Vector2(0, 1),
            spawn_offset=pygame.Vector2(0, 20),
            bullet_size=(5, 12),
        )
        es.bind_spawner(self.add_object)
        enemy.add_component(es)
        self.add_object(enemy)

    def _spawn_boss(self) -> None:
        if self._boss_spawned:
            return
        self._boss_spawned = True
        self._boss_active = True

        w, _ = self.screen_size
        boss = GameObj(
            "TetoBoss",
            GameObjectTag.BOSS,
            position=(w // 2, -50),
            size=(300, 300),
            color=(60, 120, 255),
            collider_size=(300, 300),
            image_path=str(_TEXTURES / "bagette_boss.png"),
        )
        health = Health(max_hp=200)
        health.on_death = self._on_boss_killed
        boss.add_component(health)
        boss.add_component(DamageReceiver(immune_tags={GameObjectTag.BOSS}))
        boss.add_component(BossController(target_y=100.0))
        mid_shooter = AutoSpreadShooter(
            fire_interval=0.5,
            damage=1,
            bullet_speed=260,
            owner_tag=GameObjectTag.ENEMY,
            direction=pygame.Vector2(0, 1),
            spawn_offset=pygame.Vector2(0, 28),
            bullet_size=(6, 14),
        )

        mid_shooter.bind_spawner(self.add_object)
        boss.add_component(mid_shooter)
        self._boss = boss
        self.add_object(boss)

        if self.sound:
            self.sound.play_music_key("boss_bagette", force=True)

    def on_exit(self) -> None:
        if self.sound:
            self.sound.stop_music()
        super().on_exit()

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            pygame.event.post(pygame.event.Event(pygame.QUIT))

    def update(self, dt: float) -> None:
        engine = getattr(self, "_engine", None)
        if hasattr(self, "_player") and engine:
            pc = self._player.get(PlayerController)
            if pc:
                pc.apply_input(engine.input.movement_vector())

        if not self._boss_spawned:
            self._spawn_timer += dt
            if self._spawn_timer >= 0.5:
                self._spawn_timer = 0
                self._spawn_enemy()

        self._update_objects(dt)

    def draw(self, surface: pygame.Surface) -> None:
        w, h = self.screen_size
        pygame.draw.rect(surface, (30, 35, 55), (0, 0, w, h))
        for y in range(0, h, 40):
            pygame.draw.line(surface, (40, 48, 70), (0, y), (w, y), 1)
        self._draw_objects(surface)
        if self.particles:
            self.particles.draw(surface)
        if self._font and hasattr(self, "_player"):
            hp = self._player.get(Health)
            status = f"HP {hp.hp}/{hp.max_hp}  |  처치 {self._kill_count}/{BOSS_KILL_THRESHOLD}"
            if self._boss_active and hasattr(self, "_boss"):
                boss_hp = self._boss.get(Health)
                if boss_hp:
                    status += f"  |  BOSS HP {boss_hp.hp}/{boss_hp.max_hp}"
            txt = self._font.render(
                f"{status}  |  WASD 이동  자동사격",
                True,
                (220, 220, 230),
            )
            surface.blit(txt, (12, 12))
            if self._boss_active:
                warn = self._font.render("보스 출현!", True, (100, 160, 255))
                surface.blit(warn, (12, 36))
