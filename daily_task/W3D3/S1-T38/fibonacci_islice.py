"""W3D3 - S1-T38 (Part 2): Infinite Fibonacci generator sliced with itertools.islice."""

from collections.abc import Iterator
from itertools import islice


def fibonacci_sequence() -> Iterator[int]:
    """Yield an infinite Fibonacci sequence (0, 1, 1, 2, 3, 5, ...)."""
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b


def take_fibonacci(count: int) -> list[int]:
    """Return the first `count` Fibonacci numbers using itertools.islice."""
    if count < 0:
        raise ValueError("Count cannot be negative")
    return list(islice(fibonacci_sequence(), count))


if __name__ == "__main__":
    print("First 10 Fibonacci numbers:", take_fibonacci(10))
    # Slice indices 5 through 9 without computing anything past index 9
    mid_slice = list(islice(fibonacci_sequence(), 5, 10))
    print("Fibonacci indices 5..9    :", mid_slice)