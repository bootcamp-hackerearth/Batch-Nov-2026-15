# S1-T22 – Decorators & Closures

## 1. Topic Overview

Python provides two useful features called **closures** and **decorators**.

- A **closure** is a function that remembers variables from the environment in which it was created, even after the outer function has finished executing.
- A **decorator** is a function that takes another function, adds or modifies its behaviour, and returns the modified function.

These concepts help us write reusable code without repeatedly changing the original functions.

In MFG-CP-03, decorators can be useful for adding logging, execution-time measurement, validation, and access checks around operations such as backward trace and forward trace.

---

## 2. Functions as First-Class Objects

Before learning decorators, we need to understand one important Python concept.

In Python, functions are treated as **first-class objects**. This means:

1. A function can be stored in a variable.
2. A function can be passed as an argument to another function.
3. A function can be returned from another function.
4. A function can be stored in a list or dictionary.

### Example

```python
def greet():
    print("Hello, trainee!")

# Store the function in a variable.
message = greet

# Call the function through the variable.
message()
```

Output:

```text
Hello, trainee!
```

Notice that `greet` and `greet()` are different:

- `greet` refers to the function itself.
- `greet()` executes the function.

This ability to pass functions around is the foundation of decorators.

---

## 3. Closures

### 3.1 What is a Closure?

A closure is an inner function that remembers variables belonging to its outer function, even after the outer function has completed execution.

A closure generally involves three things:

1. An outer function.
2. An inner function defined inside the outer function.
3. The inner function accessing a variable from the outer function.

### 3.2 Basic Example

```python
def outer_function():
    message = "Welcome to MFG-CP-03"

    def inner_function():
        print(message)

    return inner_function


result = outer_function()
result()
```

Output:

```text
Welcome to MFG-CP-03
```

### How does this work?

1. `outer_function()` is called.
2. The variable `message` is created.
3. `inner_function()` is defined inside it.
4. The outer function returns the inner function.
5. The outer function finishes executing.
6. We call `result()`.
7. The inner function can still access `message`.

Normally, local variables belong to the function in which they are created. A closure allows the inner function to retain access to the variables it needs.

### 3.3 Why are Closures Used?

Closures are useful when:

- We want to preserve data between function calls.
- We want to create functions with customized behaviour.
- We want to avoid using unnecessary global variables.
- We want to maintain private state inside a function.

### 3.4 Closure with a Changing Value

```python
def create_counter():
    count = 0

    def increment():
        nonlocal count
        count += 1
        return count

    return increment


counter = create_counter()

print(counter())
print(counter())
print(counter())
```

Output:

```text
1
2
3
```

Here, `nonlocal` allows the inner function to modify the variable `count` from the nearest enclosing function scope.

Without `nonlocal`, assigning to `count` inside `increment()` would create a new local variable instead of updating the outer variable.

### 3.5 Where Can Closures Be Used in MFG-CP-03?

Imagine that we want to create separate counters for different manufacturing operations.

A closure could maintain the number of times a particular operation is executed.

For example:

- Production order processing counter.
- Backward trace execution counter.
- Shipment processing counter.

Each counter can maintain its own value without sharing a global variable.

---

## 4. Decorators

### 4.1 What is a Decorator?

A decorator is a function that takes another function as an argument and returns a function with additional behaviour.

It allows us to extend a function without modifying its original implementation.

Decorators are commonly used for:

- Logging.
- Authentication and authorization.
- Input validation.
- Measuring execution time.
- Caching results.
- Access control.

### 4.2 Understanding a Decorator Without @ Syntax

First, let's understand the basic mechanism.

```python
def greet():
    print("Hello!")


def add_message(func):
    def wrapper():
        print("Before function execution")
        func()
        print("After function execution")

    return wrapper


new_greet = add_message(greet)
new_greet()
```

Output:

```text
Before function execution
Hello!
After function execution
```

### Explanation

1. `greet()` is the original function.
2. `add_message()` accepts a function as an argument.
3. It defines an inner function called `wrapper()`.
4. `wrapper()` executes additional statements before and after the original function.
5. `func()` calls the original function.
6. The decorator returns the wrapper function.
7. Calling `new_greet()` executes the enhanced behaviour.

The original `greet()` function was not directly modified.

### 4.3 Using the @ Decorator Syntax

Python provides a shorter way to apply decorators using the `@` symbol.

```python
def add_message(func):
    def wrapper():
        print("Before function execution")
        func()
        print("After function execution")

    return wrapper


@add_message
def greet():
    print("Hello!")


greet()
```

Output:

```text
Before function execution
Hello!
After function execution
```

The following two statements are equivalent:

```python
@add_message
def greet():
    print("Hello!")
```

And:

```python
def greet():
    print("Hello!")


greet = add_message(greet)
```

The `@add_message` syntax makes decorators easier to read and apply.

---

## 5. Decorators with Arguments

In real applications, functions often accept arguments. Therefore, a decorator should be able to handle functions with different arguments.

We can use `*args` and `**kwargs` inside the wrapper.

- `*args` collects positional arguments.
- `**kwargs` collects keyword arguments.

### Example

```python
def log_execution(func):
    def wrapper(*args, **kwargs):
        print(f"Executing: {func.__name__}")

        result = func(*args, **kwargs)

        print(f"Completed: {func.__name__}")
        return result

    return wrapper


@log_execution
def calculate_total(quantity, price):
    return quantity * price


total = calculate_total(10, 250)

print("Total:", total)
```

Output:

```text
Executing: calculate_total
Completed: calculate_total
Total: 2500
```

### Why use *args and **kwargs?

Suppose one function accepts two arguments and another accepts five arguments.

Instead of writing a separate decorator for each function, `*args` and `**kwargs` allow the same decorator to support different function signatures.

**Important:** The wrapper returns `result` so that the decorated function preserves its original return value.

---

## 6. functools.wraps

When we decorate a function, Python may expose the wrapper's name and documentation instead of the original function's metadata.

To preserve the original function's metadata, we use `functools.wraps`.

### Example

```python
from functools import wraps


def log_execution(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print("Function started")

        result = func(*args, **kwargs)

        print("Function completed")
        return result

    return wrapper


@log_execution
def backward_trace(serial_no):
    """Trace the parent lots of a serial number."""
    print(f"Tracing serial: {serial_no}")


backward_trace("S1001")

print(backward_trace.__name__)
print(backward_trace.__doc__)
```

The function name remains `backward_trace`, and its original docstring is preserved.

**Best practice:** Use `@wraps(func)` when writing decorators.

---

## 7. Practical Example – Decorator in MFG-CP-03

Consider the backward trace functionality in our project.

The `backward_trace()` function discovers parent lots and associated production orders for a given serial number or lot.

We may want to record when the function starts and finishes without adding logging statements throughout the actual tracing algorithm.

We can achieve this using a decorator.

```python
from functools import wraps


def trace_logger(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Starting trace operation: {func.__name__}")

        result = func(*args, **kwargs)

        print(f"Trace operation completed: {func.__name__}")

        return result

    return wrapper


@trace_logger
def backward_trace(serial_no):
    print(f"Tracing serial number: {serial_no}")

    return {
        "lots": [101, 102],
        "production_orders": [1]
    }


result = backward_trace("S1001")

print(result)
```

Output:

```text
Starting trace operation: backward_trace
Tracing serial number: S1001
Trace operation completed: backward_trace
{'lots': [101, 102], 'production_orders': [1]}
```

*Note: The example uses sample data to demonstrate the decorator. It is not the actual genealogy tracing implementation.*

### Connection to our project

The same concept can later be applied to:

- `backward_trace()` – log when a backward trace starts and finishes.
- `forward_trace()` – log forward trace execution.
- Recall operations – record when a recall analysis is performed.
- Shipment processing – record the execution of shipment-related operations.

The decorator keeps additional behaviour separate from the core business logic.

For example, our backward trace algorithm can continue focusing on genealogy traversal while a decorator handles execution logging.

---

## 8. Closures vs Decorators

| Feature | Closures | Decorators |
|---|---|---|
| Meaning | Inner function remembers outer variables | Function adds behaviour to another function |
| Main purpose | Preserve data and state | Extend existing functionality |
| Structure | Nested functions | Usually nested functions |
| Common use | Counters and customized functions | Logging, validation and timing |
| Relationship | Can be used to build decorators | Commonly implemented using closures |

**Remember:** Many decorators are implemented using closures, but not every closure is a decorator.

---

## 9. Important Terms to Remember

| Term | Simple meaning |
|---|---|
| First-class function | A function that can be passed around like other objects |
| Inner function | A function defined inside another function |
| Outer function | The function containing another function |
| Closure | An inner function that remembers variables from its outer scope |
| Decorator | A function that enhances another function |
| Wrapper | The inner function that adds additional behaviour |
| `@` syntax | Short syntax for applying a decorator |
| `*args` | Accepts multiple positional arguments |
| `**kwargs` | Accepts multiple keyword arguments |
| `nonlocal` | Allows modification of a variable in an enclosing function |
| `functools.wraps` | Preserves the decorated function's metadata |

---

## 10. Common Mistakes

1. **Calling a function instead of passing it:** Use `func`, not `func()`, when passing the function itself to a decorator.
2. **Forgetting to return the wrapper:** A decorator should return the wrapper function.
3. **Forgetting to call the original function:** The wrapper must call `func(*args, **kwargs)` if it is supposed to execute the original function.
4. **Forgetting the original return value:** Return the result of the original function when its output must be preserved.
5. **Ignoring function arguments:** Use `*args` and `**kwargs` to support different function signatures.
6. **Not using `functools.wraps`:** This can cause the decorated function to lose its original name and documentation metadata.
7. **Confusing closure and decorator:** A closure preserves access to outer variables; a decorator enhances another function.

---

## 11. How This Connects to MFG-CP-03

Our project manages production records, genealogy relationships, serial numbers, and shipments.

Decorators and closures can help us keep the application organized.

| Project area | Possible application |
|---|---|
| Backward trace | Log trace execution |
| Forward trace | Measure execution time |
| Recall analysis | Validate or log recall operations |
| Shipment processing | Record processing activity |
| Production operations | Maintain operation-specific counters |

These are possible applications for the project as it develops, not requirements to modify every function today.

---

## 12. Quick Revision – Explain in Your Own Words

1. What does it mean that functions are first-class objects in Python?
2. What is a closure?
3. Why does an inner function remember variables from its outer function?
4. What is the purpose of the `nonlocal` keyword?
5. What is a decorator?
6. What is the role of a wrapper function?
7. What does the `@` symbol do?
8. Why do we use `*args` and `**kwargs`?
9. What is the purpose of `functools.wraps`?
10. How could a decorator help with logging in the MFG-CP-03 backward trace functionality?

## 13. Five Points I Should Be Able to Explain

By the end of this task, I should be able to explain:

1. Python functions can be passed as arguments and returned from other functions.
2. Closures allow inner functions to remember variables from their outer functions.
3. Decorators extend the behaviour of existing functions without changing their core implementation.
4. The `@` syntax provides a simple way to apply decorators, while `*args` and `**kwargs` make wrappers flexible.
5. In MFG-CP-03, decorators can help add logging, validation, and execution monitoring around traceability operations.

---

**Conclusion**

Closures help functions remember data from their surrounding scope. Decorators use this function behaviour to add reusable functionality to existing functions. Both concepts help us write cleaner, more maintainable Python applications.
