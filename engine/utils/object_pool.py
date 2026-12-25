from __future__ import annotations

from collections import deque
from typing import Callable, Generic, TypeVar

T = TypeVar("T")


class ObjectPool(Generic[T]):
    """총알 등 빈번 생성/파괴 객체 재사용."""

    def __init__(
        self,
        factory: Callable[[], T],
        reset: Callable[[T], None],
        prewarm: int = 0,
    ) -> None:
        self._factory = factory
        self._reset = reset
        self._available: deque[T] = deque()
        self._active: set[T] = set()
        for _ in range(prewarm):
            self._available.append(factory())

    def acquire(self) -> T:
        if self._available:
            obj = self._available.popleft()
        else:
            obj = self._factory()
        self._active.add(obj)
        return obj

    def release(self, obj: T) -> None:
        if obj not in self._active:
            return
        self._active.discard(obj)
        self._reset(obj)
        self._available.append(obj)
