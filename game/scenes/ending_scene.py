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


class EndingScene(Scene):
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

마침내 바게트 군주를 물리치고 황녀를 구출한 당신은\n
마법의 효모를 되찾아 밀가루 왕국에 평화를 가져왔다.\n
황녀는 당신의 용기와 헌신에 깊이 감사하며\n
왕국의 영웅으로서 당신을 환영하였다.\n
왕국 곳곳에서는 승리를 축하하는 축제가 열렸고,\n
영웅을 기리는 노래와 이야기가 퍼져나갔다.\n
당신의 모험은 전설이 되어 후세에 길이 남을 것이며\n
밀가루 왕국은 다시는 어둠에 휩싸이지 않을 것이다.\n
당신의 이름은 영원히 기억될 것이다.\n
"""
        lines = self.story_str.split('\n')
        self._rendered_lines = []

        for line in lines:
            if line or len(self._rendered_lines) > 0:  # 빈 줄도 간격 유지
                self._rendered_lines.append(line)

    def _finish(self) -> None:
        self._done = True

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, dt: float) -> None:
        self._update_objects(dt)
        if self._done:
            self._engine.scenes.switch(self.name)
        if getattr(self, "_placeholder", False):
            self._timer = getattr(self, "_timer", 0) + dt
            if self._timer > 30.0:
                self._finish()

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill((0, 0, 0))
        self._draw_objects(surface)
        if getattr(self, "_placeholder", False):
            font = pygame.font.SysFont("malgungothic", 20)


            scrolling_offset = (self._timer * 50) - 400
            
            # 각 라인을 수직으로 배치
            y_pos = surface.get_height() // 2 - scrolling_offset
            for line in self._rendered_lines:
                line_msg = font.render(line, True, (200, 200, 200))

                line_rect = line_msg.get_rect(center=(surface.get_width() // 2, y_pos))
                surface.blit(line_msg, line_rect)
                y_pos += line_msg.get_height() + 2


