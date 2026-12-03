name = "Arun"

def display():
    print(name)

display()
print(name)

#global
count = 0

def increment():
    global count
    count += 1

increment()
increment()

print(count)

#nonlocal
def outer():
    count = 0

    def inner():
        nonlocal count
        count += 1

    inner()
    inner()

    print(count)

outer()