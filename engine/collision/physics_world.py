from __future__ import annotations

from engine.collision.collider import Collider
from engine.core.game_object import GameObject


class PhysicsWorld:
    """씬 내 모든 Collider에 대해 enter/stay/exit 이벤트를 발행."""

    def __init__(self) -> None:
        self._colliders: list[Collider] = []

    def register(self, collider: Collider) -> None:
        if collider not in self._colliders:
            self._colliders.append(collider)

    def unregister(self, collider: Collider) -> None:
        if collider in self._colliders:
            self._colliders.remove(collider)
        for other in list(collider._active_contacts):
            collider._active_contacts.discard(other)
            other._active_contacts.discard(collider)
            collider._invoke_exit(other)
            other._invoke_exit(collider)

    def collect_from_scene(self, objects: list[GameObject]) -> None:
        self._colliders.clear()
        for go in objects:
            if not go.active:
                continue
            col = go.get(Collider)
            if col and col.enabled:
                self.register(col)

    def step(self) -> None:
        active = [
            c
            for c in self._colliders
            if c.enabled and c.game_object and c.game_object.active
        ]
        n = len(active)
        for i in range(n):
            a = active[i]
            for j in range(i + 1, n):
                b = active[j]
                # 레이어 필터와 공간 겹침을 분리 — mask/category 버그 방지
                if not a.layer_compatible(b):
                    self._handle_separation(a, b)
                    continue
                if not a.rect.colliderect(b.rect):
                    self._handle_separation(a, b)
                    continue
                self._handle_overlap(a, b)

    def _handle_overlap(self, a: Collider, b: Collider) -> None:
        if b not in a._active_contacts:
            a._active_contacts.add(b)
            b._active_contacts.add(a)
            a._invoke_enter(b)
            b._invoke_enter(a)
        else:
            a._invoke_stay(b)
            b._invoke_stay(a)

    def _handle_separation(self, a: Collider, b: Collider) -> None:
        if b in a._active_contacts:
            a._active_contacts.discard(b)
            b._active_contacts.discard(a)
            a._invoke_exit(b)
            b._invoke_exit(a)
