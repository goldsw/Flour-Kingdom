from __future__ import annotations

from pathlib import Path
from typing import Callable

import pygame

from engine.core.component import Behaviour
from engine.rendering.texture import Texture

try:
    import cv2
except ImportError:
    cv2 = None  # type: ignore[assignment]


class VideoPlayer(Behaviour):
    """
    컷신용 영상 재생. OpenCV로 프레임을 읽어 Texture에 반영.
    pip install opencv-python 필요.
    """

    def __init__(
        self,
        video_path: str | Path | None = None,
        loop: bool = False,
        fit_size: tuple[int, int] | None = None,
    ) -> None:
        super().__init__()
        self.video_path = Path(video_path) if video_path else None
        self.loop = loop
        self.fit_size = fit_size
        self._cap = None
        self._playing = False
        self._finished = False
        self.on_finished: Callable[[], None] | None = None

    def load(self, path: str | Path) -> None:
        if cv2 is None:
            raise ImportError("opencv-python is required for VideoPlayer")
        self.release()
        self.video_path = Path(path)
        self._cap = cv2.VideoCapture(str(self.video_path))

    def play(self) -> None:
        self._playing = True
        self._finished = False

    def stop(self) -> None:
        self._playing = False

    def update(self, dt: float) -> None:
        if not self._playing or cv2 is None or self._cap is None:
            return
        ok, frame = self._cap.read()
        if not ok:
            if self.loop and self.video_path:
                self._cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                return
            self._playing = False
            self._finished = True
            if self.on_finished:
                self.on_finished()
            return
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        surf = pygame.surfarray.make_surface(frame_rgb.swapaxes(0, 1))
        if self.fit_size:
            surf = pygame.transform.smoothscale(surf, self.fit_size)
        tex = self.game_object.get(Texture) if self.game_object else None
        if tex:
            tex.set_surface(surf)

    def release(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None

    def on_destroy(self) -> None:
        self.release()

    @property
    def is_finished(self) -> bool:
        return self._finished
