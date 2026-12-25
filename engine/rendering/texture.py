from __future__ import annotations

from pathlib import Path

import pygame

from engine.core.component import Component


class Texture(Component):
    """스프라이트 표시. surface가 없으면 color로 사각형을 그림."""

    def __init__(
        self,
        image_path: str | Path | None = None,
        surface: pygame.Surface | None = None,
        color: tuple[int, int, int] | None = (200, 200, 200),
        size: tuple[int, int] | None = None,
        flip_x: bool = False,
        alpha: int = 255,
    ) -> None:
        super().__init__()
        self.flip_x = flip_x
        self.alpha = alpha
        self._surface: pygame.Surface | None = None
        self._color = color

        if surface is not None:
            self._surface = surface.convert_alpha()
        elif image_path is not None:
            loaded = pygame.image.load(str(image_path)).convert_alpha()
            if size:
                loaded = pygame.transform.smoothscale(loaded, size)
            self._surface = loaded
        elif size and color:
            self._surface = pygame.Surface(size, pygame.SRCALPHA)
            self._surface.fill((*color, alpha))

    @property
    def surface(self) -> pygame.Surface | None:
        return self._surface

    def set_surface(self, surface: pygame.Surface) -> None:
        self._surface = surface.convert_alpha()

    def set_color(self, color: tuple[int, int, int]) -> None:
        self._color = color
        if self._surface and self._surface.get_width() > 0:
            self._surface.fill((*color, self.alpha))

    def get_draw_surface(self) -> pygame.Surface | None:
        if self._surface is None:
            return None
        s = self._surface
        if self.flip_x:
            s = pygame.transform.flip(s, True, False)
        if self.alpha < 255:
            s = s.copy()
            s.set_alpha(self.alpha)
        return s

    def draw(
        self,
        target: pygame.Surface,
        position: pygame.Vector2,
        rotation: float = 0,
        scale: pygame.Vector2 | None = None,
    ) -> None:
        surf = self.get_draw_surface()
        if surf is None:
            return
        if scale and (scale.x != 1 or scale.y != 1):
            w = max(1, int(surf.get_width() * scale.x))
            h = max(1, int(surf.get_height() * scale.y))
            surf = pygame.transform.smoothscale(surf, (w, h))
        if rotation != 0:
            surf = pygame.transform.rotate(surf, -rotation)
        rect = surf.get_rect(center=(int(position.x), int(position.y)))
        target.blit(surf, rect)
