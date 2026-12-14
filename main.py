def hello(string):
    return "hello", string

class test:
    def __init__(self):
        pass

    def hello(self):
        return "hello world test"

    def unused(self):
        print("how did you", end="")

        print(" call me?")

def main():
    print(hello("world"))
    print(test().hello())

if __name__ == "__main__":
    main()
