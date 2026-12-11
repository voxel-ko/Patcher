import main
from patch import inject, At

@inject(main.hello, At.HEAD)
def hi(string):
    string = "freddy"

@inject(main.hello, At.BEFORE_RETURN)
def test(string):
    return " ".join(["hello", string])

@inject(main.test.hello, At.BEFORE_RETURN)
def test1(self):
    return "hi"

if __name__ == "__main__":
    main.main()
