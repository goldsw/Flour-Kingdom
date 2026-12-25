"""
보스 격파 후 컷씬 — 갈색 비행기 등장.
"""

from __future__ import annotations

import pygame

from engine.core.game_object import GameObject
from engine.core.component import Behaviour
from engine.rendering.texture import Texture
from engine.scene.scene import Scene


class _PlaneFlyby(Behaviour):
    def __init__(self, speed: float = 180.0) -> None:
        super().__init__()
        self.speed = speed

    def update(self, dt: float) -> None:
        if self.game_object is None:
            return
        self.game_object.transform.position.x += self.speed * dt


class BossCutsceneScene(Scene):
    def __init__(self, screen_size: tuple[int, int], scene_name: str, next_scene: str = "gameplay") -> None:
        super().__init__(name=scene_name)
        self.screen_size = screen_size
        self.next_scene = next_scene
        self._done = False
        self._timer = 0.0
        self._duration = 4.0

    def on_enter(self, engine) -> None:
        super().on_enter(engine)
        self._engine = engine
        if self.sound:
            self.sound.stop_music()
        w, h = self.screen_size

        plane = GameObject("BrownPlane", position=(-60, h // 2))
        plane.add_component(
            Texture(
                color=(139, 90, 43),
                size=(72, 40),
            )
        )
        plane.add_component(_PlaneFlyby(speed=200.0))
        self._plane = plane
        self.add_object(plane)

    def _finish(self) -> None:
        self._done = True

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self._finish()

    def update(self, dt: float) -> None:
        self._update_objects(dt)
        self._timer += dt

        if self._plane and self._plane.transform.position.x > self.screen_size[0] + 80:
            self._finish()
        if self._timer >= self._duration:
            self._finish()
        if self._done:
            self._engine.scenes.switch(self.next_scene)

    def draw(self, surface: pygame.Surface) -> None:
        w, h = self.screen_size
        surface.fill((25, 30, 45))
        for y in range(0, h, 48):
            pygame.draw.line(surface, (35, 42, 62), (0, y), (w, y), 1)

        self._draw_objects(surface)

        font = pygame.font.SysFont("malgungothic", 20) or pygame.font.SysFont(None, 22)
        title = font.render("보스 격파!", True, (255, 220, 120))
        surface.blit(title, title.get_rect(center=(w // 2, 60)))

        hint_font = pygame.font.SysFont("malgungothic", 20)
        hint = hint_font.render("ENTER 키를 눌러 계속", True, (160, 160, 170))
        surface.blit(hint, hint.get_rect(center=(w // 2, h - 40)))
