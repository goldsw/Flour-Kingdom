import pygame

from engine.core.component import Behaviour


class PlayerController(Behaviour):
    """WASD 이동 + 화면 클램프."""

    def __init__(self, speed: float = 280.0, margin: int = 16) -> None:
        super().__init__()
        self.speed = speed
        self.margin = margin
        self._bounds: pygame.Rect | None = None

    def set_bounds(self, size: tuple[int, int]) -> None:
        self._bounds = pygame.Rect(
            self.margin,
            self.margin,
            size[0] - self.margin * 2,
            size[1] - self.margin * 2,
        )

    def update(self, dt: float) -> None:
        if self.game_object is None:
            return
        # Input은 씬에서 engine.input을 넘겨받는 패턴 — 데모 씬에서 주입
        move = getattr(self, "_input_vector", pygame.Vector2(0, 0))
        if move.length_squared() > 0:
            self.game_object.transform.translate(move * self.speed * dt)
        if self._bounds:
            pos = self.game_object.transform.position
            pos.x = max(self._bounds.left, min(self._bounds.right, pos.x))
            pos.y = max(self._bounds.top, min(self._bounds.bottom, pos.y))

    def apply_input(self, move: pygame.Vector2) -> None:
        self._input_vector = move
