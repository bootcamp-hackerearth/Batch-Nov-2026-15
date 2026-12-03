"""W3D3 - S1-T38 (Part 1): Generator yielding even numbers."""

from collections.abc import Iterator


def even_numbers(start: int = 0, limit: int | None = None) -> Iterator[int]:
    """Yield even integers starting at or above `start` up to `limit` (inclusive)."""
    current = start if start % 2 == 0 else start + 1
    while limit is None or current <= limit:
        yield current
        current += 2


if __name__ == "__main__":
    print("Even numbers 0..10:", list(even_numbers(0, 10)))
    print("Even numbers 5..15:", list(even_numbers(5, 15)))