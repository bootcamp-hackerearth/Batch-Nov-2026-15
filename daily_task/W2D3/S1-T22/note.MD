# Python Decorators & Closures

## Part 1: Prerequisites

Functions in Python are **first-class objects**. You can store them in variables, pass them as arguments, and return them from other functions.

```python
def greet(name):
    return f"Hello, {name}"

say = greet                  # assign a function to a variable
print(say("Ravi"))

def apply(func, value):      # pass a function as an argument
    return func(value)

print(apply(greet, "Anu"))
```

---

## Part 2: Closures

A **closure** is an inner function that remembers variables from its outer function, even after the outer function has finished.

```python
def make_multiplier(n):
    def multiply(x):
        return x * n         # n is remembered from the outer function
    return multiply

double = make_multiplier(2)
triple = make_multiplier(3)
print(double(5))             # 10
print(triple(5))             # 15
```

### Three conditions for a closure
1. A nested (inner) function
2. The inner function uses a variable from the outer function
3. The outer function returns the inner function

### Changing outer variables with `nonlocal`
```python
def counter():
    count = 0
    def increment():
        nonlocal count       # needed to modify, not just read
        count += 1
        return count
    return increment

c = counter()
print(c(), c(), c())         # 1 2 3
```

---

## Part 3: Decorators

A **decorator** is a function that takes a function, adds extra behaviour, and returns a new function. It is built on closures.

### Basic decorator
```python
def my_decorator(func):
    def wrapper():
        print("Before")
        func()
        print("After")
    return wrapper

@my_decorator                # same as: say_hi = my_decorator(say_hi)
def say_hi():
    print("Hi!")

say_hi()
```

### Handling any arguments and return values
```python
def my_decorator(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        return result
    return wrapper
```

### Keep the original name with `functools.wraps`
```python
from functools import wraps

def my_decorator(func):
    @wraps(func)             # keeps __name__ and docstring
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper
```

---

## Part 4: Common Decorator Examples

### Timer
```python
import time
from functools import wraps

def timer(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {time.time() - start:.4f}s")
        return result
    return wrapper
```

### Logger
```python
def logger(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__} with {args} {kwargs}")
        return func(*args, **kwargs)
    return wrapper
```

### Decorator with arguments (needs 3 levels)
```python
def repeat(times):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for _ in range(times):
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator

@repeat(3)
def hello():
    print("Hello")
```

### Stacking decorators
```python
@timer
@logger
def add(a, b):
    return a + b
# Runs bottom to top: logger wraps add, then timer wraps that
```

---

## Quick Comparison

| Concept   | What it is                                   | Key idea                         |
|-----------|----------------------------------------------|----------------------------------|
| Closure   | Inner function remembering outer variables   | Data stays alive after return    |
| Decorator | Function that wraps another function         | `@name` is shorthand for wrapping|
| `wraps`   | Copies metadata to the wrapper               | Keeps `__name__` and docstring   |
| `nonlocal`| Lets inner function modify outer variable    | Needed for counters and state    |

---

## Handy Tips
- `@decorator` above a function means `func = decorator(func)`
- Always use `*args, **kwargs` so the decorator works with any function
- Always return the result of the wrapped function
- Always add `@wraps(func)` in your wrappers
- Decorators run at definition time; the wrapper runs at call time

## Common Mistakes
- Forgetting to `return wrapper` (the function becomes `None`)
- Forgetting to `return func(...)` inside the wrapper (result is lost)
- Calling the function in the decorator: `return func()` instead of `return wrapper`
- Writing `@repeat` instead of `@repeat(3)` for a decorator that takes arguments
- Modifying an outer variable without `nonlocal` (raises `UnboundLocalError`)
