import pytest

from patcher import overwrite, At, Slice

def test_full_overwrite():
    class Character:
        def __init__(self):
            self.health = 100

        def damage(self, damage: int) -> None:
            self.health = self.health - damage

    player = Character()
    player.damage(50)

    @overwrite(Character.damage)
    def resistances(self, damage):
        damage = damage * 0.5
        self.health = self.health - damage

    player2 = Character()
    player2.damage(50)

    assert player2.health > player.health

def test_slice_overwrite():
    def calculate_number(num1: int, num2: int):
        num1 = num1 + num2
        num2 = (num1 - num2) + num2
        num1 += num2

        return num2

    original = calculate_number(5, 2)

    @overwrite(calculate_number, Slice(
        start=At(At.Value.HEAD),
        end=At(At.Value.TAIL))
    )
    def remove_unneeded_calcs(num1, num2):
        num2 = num1 + num2

    # Current slice would remove return statement, returning None
    assert calculate_number(5, 2) != original

def test_slice_overwrite_invoke_return():
    def calculate(value: int) -> int:
        value += 10
        value = abs(value)
        value *= 2
        return value

    original = calculate(10)

    @overwrite(calculate, Slice(
        At(At.Value.INVOKE, target=abs),
        At(At.Value.BEFORE_RETURN)
    ))
    def calculate_slice(value: int):
        return value

    assert calculate(10) < original