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

def test_invoke_before_shift(capsys):
    def print_time():
        time = "12:00 PM"
        print(time)

    print_time()

    captured = capsys.readouterr()

    assert captured.out == "12:00 PM\n"

    @inject(print_time, At(At.Value.INVOKE, target=print, shift=At.Shift.BEFORE))
    def special_header():
        print("=-=[ The current time is ]=-=")

    print_time()

    captured = capsys.readouterr()

    assert captured.out == "=-=[ The current time is ]=-=\n12:00 PM\n"

def test_invoke_after_shift():
    pass

def test_invoke_ordinal():
    pass