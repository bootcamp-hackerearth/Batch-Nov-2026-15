from itertools import islice


def fibonacci():
    a, b = 0, 1

    while True:
        yield a
        a, b = b, a + b


for num in islice(fibonacci(), 10):
    print(num , end=" ")