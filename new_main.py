import main
from src.patcher import inject, At
from patcher import inject, At, overwrite, redirect

def injections():
    @inject(main.hello, At(At.Value.HEAD))
    def hi(string):
        string = "freddy"

    @inject(main.hello, At(At.Value.BEFORE_RETURN))
    def test(string):
        return " ".join(["hello", string])

    @inject(main.test.hello, At(At.Value.BEFORE_RETURN))
    def test1(self):
        self.unused()
        return "hi"

    @inject(main.test.unused, At(At.Value.INVOKE, target=print, shift=At.Shift.BEFORE, ordinal=0))
    def test2(self):
        print("haha i got here")

def redirections():
    @redirect(main.main, At(target=print))
    def new_print(value):
        print("test test test", value)

def overwrittions():
    @overwrite(main.main)
    def new_main():
        print("hi")

if __name__ == "__main__":
    #injections()
    #redirections()
    overwrittions()

    main.main()