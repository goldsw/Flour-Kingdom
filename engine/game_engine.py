from __future__ import annotations

import pygame

from engine.audio.sound_manager import SoundManager
from engine.input.input_manager import InputManager
from engine.particles.particle_system import ParticleSystem
from engine.scene.scene_manager import SceneManager


class GameEngine:
    """pygame 루프 + 씬·사운드·파티클·입력 통합."""

    def __init__(
        self,
        title: str = "밀가루 왕국 구하기",
        size: tuple[int, int] = (480, 720),
        fps: int = 60,
        fullscreen: bool = False,
    ) -> None:
        pygame.init()
        flags = pygame.FULLSCREEN if fullscreen else 0
        self.screen = pygame.display.set_mode(size, flags)
        pygame.display.set_caption(title)
        self.clock = pygame.time.Clock()
        self.fps = fps
        self.running = False
        self.size = size

        self.scenes = SceneManager()
        self.sound = SoundManager()
        self.input = InputManager()
        self.particles = ParticleSystem()

        from game.assets.asset_loader import register_game_assets

        register_game_assets(self.sound)

        # 전역 파티클용 더미 오브젝트는 씬에서 ParticleSystem을 직접 draw 호출

    def run(self, first_scene_name: str) -> None:
        self.scenes.switch(first_scene_name)
        self.running = True
        while self.running:
            dt = self.clock.tick(self.fps) / 1000.0
            self.input.begin_frame()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                self.input.process_event(event)
                self.scenes.handle_event(event)
            self.input.end_frame()

            self.scenes.update(dt, self)
            self.screen.fill((20, 24, 40))
            self.scenes.draw(self.screen)
            pygame.display.flip()
        pygame.quit()
