# Timed Decorator

import time
from functools import wraps

def timed(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        start = time.perf_counter()

        result = func(*args, **kwargs)

        end = time.perf_counter()

        execution_time = end - start

        print(f"Execution time: {execution_time:.6f} seconds")

        return result

    return wrapper


# Testing

@timed
def calculate_sum():

    total = 0

    for i in range(1000000):
        total += i

    return total


@timed
def wait_function():
    time.sleep(2)
    return "Completed!"


print("Sum:", calculate_sum())
print(wait_function())