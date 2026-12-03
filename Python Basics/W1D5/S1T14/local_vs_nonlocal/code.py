
# Global scope
x = 10

def change_global():
    global x
    x = 20

change_global()
print("Global x:", x)


# Local scope
def local_example():
    y = 50
    print("Local y:", y)

local_example()


# Nonlocal scope
def outer():
    count = 0

    def inner():
        nonlocal count
        count += 1

    inner()
    inner()

    print("Nonlocal count:", count)

outer()
