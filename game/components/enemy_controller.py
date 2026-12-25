import math
import random

import pygame

from engine.core.component import Behaviour


class EnemyController(Behaviour):
    """대파 비행기 스타일: 지그재그 하강."""

    def __init__(
        self,
        descend_speed: float = 80.0,
        zigzag_amplitude: float = 60.0,
        zigzag_frequency: float = 2.0,
    ) -> None:
        super().__init__()
        self.descend_speed = descend_speed
        self.zigzag_amplitude = zigzag_amplitude
        self.zigzag_frequency = zigzag_frequency
        self._t = random.uniform(0, math.pi * 2)
        self._base_x: float | None = None

    def start(self) -> None:
        if self.game_object:
            self._base_x = self.game_object.transform.position.x

    def update(self, dt: float) -> None:
        if self.game_object is None or self._base_x is None:
            return
        self._t += dt * self.zigzag_frequency
        tr = self.game_object.transform
        tr.position.y += self.descend_speed * dt
        tr.position.x = self._base_x + math.sin(self._t) * self.zigzag_amplitude
        if tr.position.y > 800:
            self.game_object.destroy()
