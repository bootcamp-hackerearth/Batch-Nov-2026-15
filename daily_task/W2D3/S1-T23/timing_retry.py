
"""Demonstrate timing and retry decorators."""
import time
from functools import wraps


def timed(func):
    """Measure and display function execution time."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()

        result = func(*args, **kwargs)

        end_time = time.perf_counter()

        elapsed_time = end_time - start_time

        print(
            f"[TIME] {func.__name__} "
            f"took {elapsed_time:.4f} seconds"
        )

        return result

    return wrapper


def retry(max_attempts):
    """Retry a function when it raises an exception."""

    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)

                except Exception as error:
                    print(
                        f"[RETRY] Attempt {attempt} failed: {error}"
                    )

                    if attempt == max_attempts:
                        print("[RETRY] Maximum attempts reached.")
                        raise

        return wrapper

    return decorator


# Demonstrate the timing decorator.
@timed
def process_production_records():
    """Simulate processing production records."""

    time.sleep(1)
    print("Production records processed successfully.")


# Demonstrate the retry decorator.
attempt_count = 0


@retry(max_attempts=3)
def connect_to_inverter():
    """Simulate a connection that initially fails."""

    global attempt_count
    attempt_count += 1

    print(f"Connecting to inverter... Attempt {attempt_count}")

    if attempt_count < 3:
        raise ConnectionError("Inverter connection unavailable")

    return "Successfully connected to inverter"


if __name__ == "__main__":
    print("\n--- Timing Decorator ---")
    process_production_records()

    print("\n--- Retry Decorator ---")

    try:
        result = connect_to_inverter()
        print("Result:", result)

    except ConnectionError as error:
        print("Connection failed:", error)
