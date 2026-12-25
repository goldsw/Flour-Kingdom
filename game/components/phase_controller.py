from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from engine.core.component import Behaviour


@dataclass
class BossPhase:
    name: str
    hp_threshold: float  # 0~1, 이 비율 이하로 HP가 떨어지면 전환
    on_enter: Callable[[], None] | None = None


class PhaseController(Behaviour):
    """보스 Phase 1/2 전환 (기획서: 대파 항공모함, 바게트 폭격기)."""

    def __init__(self, phases: list[BossPhase]) -> None:
        super().__init__()
        self.phases = sorted(phases, key=lambda p: p.hp_threshold, reverse=True)
        self._index = 0
        self._get_hp_ratio: Callable[[], float] | None = None

    def bind_hp_ratio(self, getter: Callable[[], float]) -> None:
        self._get_hp_ratio = getter

    @property
    def current_phase(self) -> BossPhase | None:
        if not self.phases:
            return None
        return self.phases[self._index]

    def update(self, dt: float) -> None:
        if self._get_hp_ratio is None or self._index >= len(self.phases) - 1:
            return
        ratio = self._get_hp_ratio()
        next_phase = self.phases[self._index + 1]
        if ratio <= next_phase.hp_threshold:
            self._index += 1
            if next_phase.on_enter:
                next_phase.on_enter()
