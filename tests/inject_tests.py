from patcher import inject, At

def test_head():
    def damage_player(health: int, damage: int) -> int:
        return health - damage

    health = 100
    damage = 10

    health = damage_player(health, damage)

    assert health < 100

    @inject(damage_player, At(At.Value.HEAD))
    def negative_damage(health, damage):
        damage = damage * -1

    health = damage_player(health, damage)

    assert health == 100

def test_tail():
    pass

def test_before_return():
    def is_even(num: int) -> bool:
        if num % 2 == 0:
            return True # Even
        else:
            return False # Odd

    assert is_even(5) is False
    assert is_even(4) is True

    @inject(is_even, At(At.Value.BEFORE_RETURN, ordinal=0))
    def flip_even(num: int) -> bool:
        print(num, ' even')
        return False

    @inject(is_even, At(At.Value.BEFORE_RETURN, ordinal=1))
    def flip_odd(num: int) -> bool:
        print(num, ' odd')
        return True

    assert is_even(5) is True
    assert is_even(4) is False

def test_invoke_no_shift():
    pass

def test_invoke_left_shift():
    pass

def test_invoke_right_shift():
    pass