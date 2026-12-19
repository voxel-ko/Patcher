from patcher import redirect, At

def test_redirect(capsys):
    def countdown():
        print("3")
        print("2")
        print("1")

    countdown()

    captured = capsys.readouterr()

    assert captured.out == "3\n2\n1\n"

    @redirect(countdown, At(target=print))
    def countup(values):
        print(4 - int(values))

    countdown()

    captured = capsys.readouterr()

    assert captured.out == "1\n2\n3\n"

def test_redirect_ordinal(capsys):
    def countdown():
        print("3")
        print("2")
        print("1")

    countdown()

    captured = capsys.readouterr()

    assert captured.out == "3\n2\n1\n"

    @redirect(countdown, At(target=print, ordinal=2))
    def count_zero(values):
        print(values + "\n0")

    countdown()

    captured = capsys.readouterr()

    assert captured.out == "3\n2\n1\n0\n"