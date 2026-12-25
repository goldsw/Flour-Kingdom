import math

import pygame

from engine.core.component import Behaviour


class BossController(Behaviour):
    """보스: 화면 상단 중앙까지 진입 후 천천히 좌우 이동."""

    def __init__(
        self,
        target_y: float = 120.0,
        descend_speed: float = 50.0,
        hover_amplitude: float = 80.0,
        hover_frequency: float = 1.2,
    ) -> None:
        super().__init__()
        self.target_y = target_y
        self.descend_speed = descend_speed
        self.hover_amplitude = hover_amplitude
        self.hover_frequency = hover_frequency
        self._t = 0.0
        self._base_x: float | None = None
        self._hovering = False

    def start(self) -> None:
        if self.game_object:
            self._base_x = self.game_object.transform.position.x

    def update(self, dt: float) -> None:
        if self.game_object is None or self._base_x is None:
            return
        tr = self.game_object.transform
        if not self._hovering:
            tr.position.y += self.descend_speed * dt
            if tr.position.y >= self.target_y:
                tr.position.y = self.target_y
                self._hovering = True
        self._t += dt * self.hover_frequency
        tr.position.x = self._base_x + math.sin(self._t) * self.hover_amplitude
