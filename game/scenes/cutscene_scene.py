"""
컷신 씬 — VideoPlayer 또는 SpriteAnimator로 연출.
assets/cutscene.mp4 또는 assets/cutscene/frame_*.png 를 넣으면 자동 재생 시도.
"""

from __future__ import annotations

from pathlib import Path

import pygame

from game.assets.paths import ASSETS_ROOT
from engine.core.game_object import GameObject
from engine.rendering.texture import Texture
from engine.rendering.video_player import VideoPlayer
from engine.scene.scene import Scene


class CutsceneScene(Scene):
    def __init__(self, screen_size: tuple[int, int],scene_name: str, next_scene: str = "gameplay") -> None:
        super().__init__(name=scene_name)
        self.screen_size = screen_size
        self.next_scene = next_scene
        self._done = False
        self._use_video = False

    def on_enter(self, engine) -> None:
        super().on_enter(engine)
        w, h = self.screen_size
        go = GameObject("Cutscene", position=(w // 2, h // 2))
        tex = Texture(color=(0, 0, 0), size=(w, h))
        go.add_component(tex)

        video_path = ASSETS_ROOT / "cutscene.mp4"
        frame_dir = ASSETS_ROOT / "cutscene"

        # 원래 컷씬에서 video_player 로 재생을 하려고 했는데 시간이 부족.. placeholder 텍스트로 대체
        self._placeholder = True

        self.add_object(go)
        self._engine = engine
        self.set_story()

    def set_story(self) -> None:
        self.story_str = """

서기 401년, 밀가루 왕국에는\n
존경받는 황녀가 존재하였다.\n
황녀는 마법의 효모의 힘을 사용하며\n
왕국을 평화롭게 유지시키고 있었는데\n
어느 날 마법 효모의 힘을 노리고\n
바게트 왕국과 대파 왕국이 손을 잡아\n
왕국의 궁전인 밀가루 성을 장악하였다.\n
미처 황녀가 도망가기도 전에 성은 함락되었고\n
마법의 효모의 힘은 점차 약해져가고 있다.\n
그대는 왕국 최후의 비행마법사로써\n
바게트 군주로부터 황녀를 구출하고,\n
마법의 효모를 되찾아야 한다.\n
왕국을 구할 수 있는 마지막 기회여\n
그대에게 효모가 함께하길...\n
"""
        lines = self.story_str.split('\n')
        self._rendered_lines = []

        for line in lines:
            if line or len(self._rendered_lines) > 0:  # 빈 줄도 간격 유지
                self._rendered_lines.append(line)








    def _finish(self) -> None:
        self._done = True

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self._finish()


    def update(self, dt: float) -> None:
        self._update_objects(dt)
        if self._done:
            self._engine.scenes.switch(self.next_scene)
        if getattr(self, "_placeholder", False):
            self._timer = getattr(self, "_timer", 0) + dt
            if self._timer > 33.0:
                self._finish()

    


    def draw(self, surface: pygame.Surface) -> None:
        surface.fill((0, 0, 0))
        self._draw_objects(surface)
        if getattr(self, "_placeholder", False):
            font = pygame.font.SysFont("malgungothic", 22)


            scrolling_offset = (self._timer * 50) - 400
            
            # 각 라인을 수직으로 배치
            y_pos = surface.get_height() // 2 - scrolling_offset
            for line in self._rendered_lines:
                line_msg = font.render(line, True, (200, 200, 200))

                line_rect = line_msg.get_rect(center=(surface.get_width() // 2, y_pos))
                surface.blit(line_msg, line_rect)
                y_pos += line_msg.get_height() + 2



            hint = font.render("Enter 키를 눌러 건너뛰기", True, (140, 140, 160))
            surface.blit(
                hint,
                hint.get_rect(
                    center=(surface.get_width() - hint.get_width() // 2 - 10,
                             surface.get_height() - hint.get_height() // 2 - 10)
                ),
            )

