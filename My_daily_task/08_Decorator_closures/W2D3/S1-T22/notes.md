# Decorators & Closures 

## Overview

Decorators and Closures are advanced Python concepts that help write reusable and maintainable code. They are commonly used for logging, validation, authentication, caching, and modifying function behavior.

---

## Key Terms

- Function
- Nested Function
- Closure
- Decorator
- Wrapper Function
- @ Syntax
- Nonlocal Variable

---

## 1. Closures

### What is it?

A closure is a function defined inside another function that remembers and can access variables from the outer function even after the outer function has finished executing.

### Why use it?

- Preserve state between function calls.
- Avoid using global variables.
- Create customized functions.

### Example

```python
def greet(name):
    def message():
        print("Hello", name)

    return message

welcome = greet("Vethavarshini")
welcome()
```

### Output

```text
Hello Vethavarshini
```

### Real-world Use Case

Creating customized messages, settings, or configurations that retain values for later use.

---

## 2. Decorators

### What is it?

A decorator is a function that adds extra functionality to another function without changing its original code.

### Why use it?

- Reduce duplicate code.
- Add logging, validation, or timing functionality.
- Improve code reusability.

### Example

```python
def decorator_function(func):

    def wrapper():
        print("Before Function")

        func()

        print("After Function")

    return wrapper


@decorator_function
def display():
    print("Inside Function")

display()
```

### Output

```text
Before Function
Inside Function
After Function
```

### Real-world Use Case

Adding logging, authentication checks, or execution tracking before running a function.

---

## Difference Between Closure and Decorator

| Closure | Decorator |
|-----------|------------|
| Remembers outer function variables | Modifies behavior of another function |
| Returns a function | Takes a function as input |
| Used for maintaining state | Used for extending functionality |

---
