import pygame


class InputManager:
    """WASD + 공격 키 등 통합 입력."""

    def __init__(self) -> None:
        self._keys = pygame.key.get_pressed()
        self._just_pressed: set[int] = set()
        self._just_released: set[int] = set()

    def process_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            self._just_pressed.add(event.key)
        elif event.type == pygame.KEYUP:
            self._just_released.add(event.key)

    def begin_frame(self) -> None:
        self._keys = pygame.key.get_pressed()

    def end_frame(self) -> None:
        self._just_pressed.clear()
        self._just_released.clear()

    def key_down(self, key: int) -> bool:
        return bool(self._keys[key])

    def key_pressed(self, key: int) -> bool:
        return key in self._just_pressed

    def movement_vector(self) -> pygame.Vector2:
        v = pygame.Vector2(0, 0)
        if self.key_down(pygame.K_a) or self.key_down(pygame.K_LEFT):
            v.x -= 1
        if self.key_down(pygame.K_d) or self.key_down(pygame.K_RIGHT):
            v.x += 1
        if self.key_down(pygame.K_w) or self.key_down(pygame.K_UP):
            v.y -= 1
        if self.key_down(pygame.K_s) or self.key_down(pygame.K_DOWN):
            v.y += 1
        if v.length_squared() > 0:
            v = v.normalize()
        return v
