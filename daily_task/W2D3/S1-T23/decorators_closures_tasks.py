"""
Decorators & Closures Tasks (single file)
1. Closure that returns a multiplier function
2. Logging decorator
3. @timed and @retry(max_attempts)
4. Apply all decorators to sample functions and test them
"""
import random
import time
from functools import wraps


# ---------- Task 1: Closure that returns a multiplier function ----------
def make_multiplier(n):
    def multiply(x):
        return x * n        # n is remembered from the outer function
    return multiply


# ---------- Task 2: Logging decorator ----------
def logger(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[LOG] Calling {func.__name__} with args={args}, kwargs={kwargs}")
        result = func(*args, **kwargs)
        print(f"[LOG] {func.__name__} returned {result!r}")
        return result
    return wrapper


# ---------- Task 3: @timed and @retry(max_attempts) ----------
def timed(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"[TIMED] {func.__name__} took {elapsed:.4f}s")
        return result
    return wrapper


def retry(max_attempts):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"[RETRY] Attempt {attempt}/{max_attempts} failed: {e}")
                    if attempt == max_attempts:
                        print("[RETRY] All attempts failed.")
                        raise
        return wrapper
    return decorator


# ---------- Task 4: Sample functions using the decorators ----------
@logger
def add(a, b):
    """Add two numbers."""
    return a + b


@timed
def slow_sum(n):
    """Sum numbers up to n (deliberately slow)."""
    time.sleep(0.2)
    return sum(range(n + 1))


# fails twice, then succeeds, so retry has something to recover from
call_count = {"n": 0}


@retry(max_attempts=3)
def flaky_connection():
    call_count["n"] += 1
    if call_count["n"] < 3:
        raise ConnectionError("Server not reachable")
    return "Connected!"


@retry(max_attempts=2)
def always_fails():
    raise ValueError("This never works")


# stacked decorators: retry wraps timed wraps logger
@retry(max_attempts=3)
@timed
@logger
def unstable_divide(a, b):
    if random.random() < 0.5:
        raise RuntimeError("Random glitch")
    return a / b


def run_tests():
    print("=== Test 1: Closure multiplier ===")
    double = make_multiplier(2)
    triple = make_multiplier(3)
    assert double(5) == 10
    assert triple(5) == 15
    print("double(5) =", double(5), "| triple(5) =", triple(5))

    print("\n=== Test 2: Logging decorator ===")
    assert add(2, 3) == 5
    assert add.__name__ == "add"          # wraps keeps the name
    assert add.__doc__ == "Add two numbers."

    print("\n=== Test 3: @timed ===")
    assert slow_sum(100) == 5050

    print("\n=== Test 4: @retry (succeeds on 3rd try) ===")
    assert flaky_connection() == "Connected!"
    assert call_count["n"] == 3

    print("\n=== Test 5: @retry (always fails) ===")
    try:
        always_fails()
    except ValueError:
        print("Caught ValueError after retries, as expected.")

    print("\n=== Test 6: Stacked decorators ===")
    random.seed(1)
    try:
        print("Result:", unstable_divide(10, 4))
    except RuntimeError:
        print("Failed after all attempts.")

    print("\nAll tests passed!")


if __name__ == "__main__":
    run_tests()
