# Python – Decorators & Closures

## 1. Closures

- A closure is a function that remembers variables from its enclosing function even after the enclosing function has finished executing.
- Helps maintain data without using global variables.

### Example

```python
def outer():
    message = "Hello"

    def inner():
        print(message)

    return inner

func = outer()
func()
```

**Output:** `Hello`

**Remember:**
- Inner function accesses outer function's variable.
- `return inner` returns the function itself, not its execution result.
- The inner function remembers `message`.

### Important Concepts
- **Enclosing scope:** Variables defined in the outer function.
- **Free variable:** A variable used inside a function but defined outside it.
- **nonlocal:** Allows modifying a variable in the enclosing function.

```python
def counter():
    count = 0

    def increment():
        nonlocal count
        count += 1
        return count

    return increment

c = counter()
print(c())  # 1
print(c())  # 2
```

---

## 2. Decorators

- A decorator is a function that modifies or extends another function's behavior without changing its original code.
- Commonly used for logging, authentication and timing.

### Basic Example

```python
def my_decorator(func):

    def wrapper():
        print("Before function")
        func()
        print("After function")

    return wrapper


@my_decorator
def greet():
    print("Hello!")

greet()
```

**Output:**
```text
Before function
Hello!
After function
```

### How does @ work?

```python
@my_decorator
def greet():
    print("Hello!")
```

Is equivalent to:

```python
def greet():
    print("Hello!")

greet = my_decorator(greet)
```

### Important Terms

- **Decorator:** Function that takes another function and returns a modified function.
- **Wrapper:** Inner function that adds extra behavior.
- **@decorator:** Shortcut for applying a decorator.
- **func:** Original function passed to the decorator.

### Decorator with Arguments

Use `*args` and `**kwargs` to support functions with different arguments.

```python
def decorator(func):
    def wrapper(*args, **kwargs):
        print("Executing function")
        return func(*args, **kwargs)
    return wrapper

@decorator
def add(a, b):
    return a + b

print(add(10, 20))
```

**Output:** `30`

---

## 3. Decorators vs Closures

| Closures | Decorators |
|---|---|
| Remembers enclosing variables | Modifies function behavior |
| Uses nested functions | Usually uses nested functions |
| Maintains state | Adds reusable functionality |
| Can exist independently | Often uses closures internally |

## Quick Revision

- Closure = Function + remembered enclosing variables.
- `nonlocal` = Modify enclosing variable.
- Decorator = Modify function behavior.
- Wrapper = Function inside decorator.
- `@` = Shortcut to apply decorator.
- `*args` = Accept multiple positional arguments.
- `**kwargs` = Accept multiple keyword arguments.
- `return func(...)` = Preserve the original function's return value.