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

# Due to the fact that Python functions return None if no return statement is found,
# implicit returns are when you do not have a return statement at the end of the function
def test_tail_implicit(capsys):
    def hello_world():
        print("Hello world")

    hello_world()

    captured = capsys.readouterr()

    assert captured.out == "Hello world\n"

    @inject(hello_world, At(At.Value.TAIL))
    def hello_program():
        print("Hello program")

    hello_world()

    captured = capsys.readouterr()

    assert captured.out == "Hello world\nHello program\n"

# Explicit returns are when you have a return statement at the end of the function
def test_tail_explicit():
    def get_hello_world():
        string = "Hello world"
        return string

    assert get_hello_world() == "Hello world"

    @inject(get_hello_world, At(At.Value.TAIL))
    def modify_world():
        string = "Goodbye world"

    assert get_hello_world() == "Goodbye world"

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

def test_invoke_after_shift(capsys):
    def calculate():
        # Helper input function
        def input(*args, **kwargs):
            return "5"

        input_num = int(input("> "))
        input_num *= 5
        input_num += 152

        print("Calculating done")

        return input_num

    calculate()

    captured = capsys.readouterr()

    assert captured.out == "Calculating done\n"

    @inject(calculate, At(At.Value.INVOKE, target=print, shift=At.shift.AFTER))
    def print_calculated():
        print(f"Calculated: {input_num}")

    calculate()

    captured = capsys.readouterr()

    assert captured.out == "Calculating done\nCalculated: 177\n"

def test_invoke_ordinal(capsys):
    def countdown():
        print("3")
        print("2")
        print("1")

    countdown()

    captured = capsys.readouterr()

    assert captured.out == "3\n2\n1\n"

    @inject(countdown, At(At.Value.INVOKE, target=print, shift=At.Shift.AFTER, ordinal=2))
    def add_zero():
        print("0")

    countdown()

    captured = capsys.readouterr()

    assert captured.out == "3\n2\n1\n0\n"