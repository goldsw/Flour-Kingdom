from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import pygame

from engine.core.component import Behaviour
from engine.rendering.texture import Texture


@dataclass
class AnimationClip:
    """프레임 텍스처 스왑 애니메이션 클립."""

    name: str
    frame_paths: list[str | Path] = field(default_factory=list)
    frame_surfaces: list[pygame.Surface] = field(default_factory=list)
    fps: float = 12.0
    loop: bool = True

    def load_frames(self) -> None:
        if self.frame_surfaces:
            return
        for p in self.frame_paths:
            self.frame_surfaces.append(
                pygame.image.load(str(p)).convert_alpha()
            )


class SpriteAnimator(Behaviour):
    """
    Texture 컴포넌트의 surface를 프레임마다 교체.
    컷신 UI·캐릭터 스프라이트·폭발 등에 사용.
    """

    def __init__(self) -> None:
        super().__init__()
        self.clips: dict[str, AnimationClip] = {}
        self._current: AnimationClip | None = None
        self._frame_index = 0
        self._timer = 0.0
        self._playing = False
        self.on_clip_finished: Callable[[str], None] | None = None

    def add_clip(self, clip: AnimationClip) -> None:
        clip.load_frames()
        self.clips[clip.name] = clip

    def play(self, clip_name: str, restart: bool = True) -> None:
        clip = self.clips.get(clip_name)
        if clip is None:
            raise KeyError(f"Animation clip not found: {clip_name}")
        if restart or self._current is not clip:
            self._current = clip
            self._frame_index = 0
            self._timer = 0.0
            self._apply_frame()
        self._playing = True

    def stop(self) -> None:
        self._playing = False

    def update(self, dt: float) -> None:
        if not self._playing or self._current is None:
            return
        clip = self._current
        self._timer += dt
        frame_duration = 1.0 / max(clip.fps, 0.001)
        while self._timer >= frame_duration:
            self._timer -= frame_duration
            self._frame_index += 1
            if self._frame_index >= len(clip.frame_surfaces):
                if clip.loop:
                    self._frame_index = 0
                else:
                    self._frame_index = len(clip.frame_surfaces) - 1
                    self._playing = False
                    if self.on_clip_finished:
                        self.on_clip_finished(clip.name)
                    break
            self._apply_frame()

    def _apply_frame(self) -> None:
        assert self.game_object is not None and self._current is not None
        tex = self.game_object.get(Texture)
        if tex is None:
            return
        frames = self._current.frame_surfaces
        if not frames:
            return
        tex.set_surface(frames[self._frame_index])
