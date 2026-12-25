from enum import Enum, auto


class GameObjectTag(Enum):
    """게임 오브젝트 분류 (충돌 필터·AI·점수 등에 사용)."""

    NONE = auto()
    PLAYER = auto()
    ENEMY = auto()
    BULLET = auto()
    ENEMY_BULLET = auto()
    ITEM = auto()
    BOSS = auto()
    ENVIRONMENT = auto()
