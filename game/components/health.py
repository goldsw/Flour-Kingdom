from engine.core.component import Component


class Health(Component):
    def __init__(self, max_hp: int = 1) -> None:
        super().__init__()
        self.max_hp = max_hp
        self.hp = max_hp
        self.is_dead = False
        self.on_death = None

    def damage(self, amount: int) -> bool:
        """데미지 적용. 사망 시 True."""
        if self.is_dead:
            return True
        self.hp = max(0, self.hp - amount)
        if self.hp <= 0:
            self.die()
        return self.is_dead

    def heal(self, amount: int) -> None:
        if self.is_dead:
            return
        self.hp = min(self.max_hp, self.hp + amount)

    def kill(self) -> None:
        self.hp = 0
        self.die()

    def die(self) -> None:
        """사망 처리(중복 호출 안전)."""
        if self.is_dead:
            return
        self.is_dead = True
        if self.on_death:
            self.on_death()
