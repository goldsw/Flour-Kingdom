from __future__ import annotations

from abc import ABC
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.core.game_object import GameObject


class Component(ABC):
    """GameObject에 붙는 모든 데이터·기능 단위."""

    def __init__(self) -> None:
        self.game_object: GameObject | None = None
        self.enabled: bool = True

    def awake(self) -> None:
        pass

    def on_destroy(self) -> None:
        pass


class Behaviour(Component):
    """매 프레임 갱신이 필요한 컴포넌트."""

    def start(self) -> None:
        pass

    def update(self, dt: float) -> None:
        pass

    def fixed_update(self, dt: float) -> None:
        pass

    def late_update(self, dt: float) -> None:
        pass
