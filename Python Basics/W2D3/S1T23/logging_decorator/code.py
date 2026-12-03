# Logging Decorator

from functools import wraps

def log_function(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        print("Function started")

        result = func(*args, **kwargs)

        print("Function finished")

        return result

    return wrapper


# Testing

@log_function
def add(a, b):
    return a + b


@log_function
def greet(name):
    return f"Hello, {name}!"


print("Addition:", add(10, 20))
print(greet("Amith"))