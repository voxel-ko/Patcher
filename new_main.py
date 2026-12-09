import main
from patch import inject, At

@inject(main.hello, At("HEAD"))
def hi(string):
    string += "5"

if __name__ == "__main__":
    main.main()
