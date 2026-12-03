
"""Integrate closures and decorators in a manufacturing example."""

import time
from functools import wraps


# 1. Closure: create a reusable multiplier.
def create_multiplier(multiplier):

    def multiply(number):
        return number * multiplier

    return multiply


# 2. Logging decorator.
def log_execution(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[LOG] Starting: {func.__name__}")

        result = func(*args, **kwargs)

        print(f"[LOG] Completed: {func.__name__}")

        return result

    return wrapper


# 3. Timing decorator.
def timed(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()

        result = func(*args, **kwargs)

        elapsed = time.perf_counter() - start

        print(f"[TIME] {func.__name__}: {elapsed:.4f} seconds")

        return result

    return wrapper


# 4. Retry decorator.
def retry(max_attempts):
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


# 5. Create a multiplier for production quantities.
double_quantity = create_multiplier(2)


# 6. Apply logging and timing decorators.
@log_execution
@timed
def calculate_production_quantity(quantity):
    """Calculate the adjusted production quantity."""

    time.sleep(0.5)

    adjusted_quantity = double_quantity(quantity)

    print(f"Adjusted quantity: {adjusted_quantity}")

    return adjusted_quantity


# 7. Apply retry decorator to a simulated connection.
connection_attempts = 0


@log_execution
@retry(max_attempts=3)
def connect_to_production_database():
    """Simulate a temporary database connection failure."""

    global connection_attempts
    connection_attempts += 1

    print(f"Connection attempt: {connection_attempts}")

    if connection_attempts < 3:
        raise ConnectionError("Database temporarily unavailable")

    return "Database connected successfully"


# 8. Execute the examples.
if __name__ == "__main__":

    print("\n--- Closure and Decorator Integration ---")

    quantity = calculate_production_quantity(50)
    print("Final quantity:", quantity)

    print("\n--- Retry and Logging Integration ---")

    try:
        result = connect_to_production_database()
        print("Result:", result)

    except ConnectionError as error:
        print("Final connection error:", error)
