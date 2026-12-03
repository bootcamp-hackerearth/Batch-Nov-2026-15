# Exceptions, Context Managers & Type Hints

## 1. Exception Handling

### What are Exceptions?
Exceptions are errors that occur while a Python program is running. Exception handling prevents the program from crashing unexpectedly.

### Key Concepts

- `try`: Contains code that may cause an error.
- `except`: Handles the error.
- `else`: Executes if no exception occurs.
- `finally`: Executes whether an exception occurs or not.
- `raise`: Manually raises an exception.
- Custom Exceptions: Create our own exception classes.

### Example

```python
try:
    num = int(input("Enter a number: "))
    print(10 / num)

except ZeroDivisionError:
    print("Cannot divide by zero!")

except ValueError:
    print("Please enter a valid number!")

else:
    print("Calculation successful!")

finally:
    print("Program completed.")
```

### Common Exceptions

| Exception | Meaning |
|---|---|
| `ValueError` | Invalid value |
| `TypeError` | Incorrect data type |
| `ZeroDivisionError` | Division by zero |
| `IndexError` | Invalid list index |
| `KeyError` | Missing dictionary key |
| `FileNotFoundError` | File does not exist |
| `NameError` | Variable is not defined |

---

## 2. Context Managers

### What are Context Managers?
Context managers manage resources such as files and automatically handle setup and cleanup operations.

The `with` statement is commonly used to work with context managers.

### Key Concepts

- `with`: Manages resources automatically.
- `__enter__()`: Executes when entering the context.
- `__exit__()`: Executes when leaving the context.
- `contextlib`: Provides utilities for creating context managers.
- `@contextmanager`: Creates a context manager using a generator.

### Example: File Handling

```python
with open("sample.txt", "w") as file:
    file.write("Hello Python!")

# File closes automatically
```

### Custom Context Manager

```python
class MyContext:
    def __enter__(self):
        print("Entering context")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        print("Exiting context")


with MyContext():
    print("Inside context")
```

**Output:**
```text
Entering context
Inside context
Exiting context
```

### Advantages

- Automatically releases resources.
- Reduces manual cleanup.
- Makes code cleaner and safer.
- Useful for files, database connections and locks.

---

## 3. Type Hints

### What are Type Hints?
Type hints specify the expected data types of variables, function parameters and return values.

They improve code readability and help tools identify potential type-related errors.

### Key Concepts

- `int`: Integer values.
- `str`: String values.
- `float`: Decimal values.
- `bool`: True or False.
- `list`: List of values.
- `dict`: Key-value pairs.
- `Optional`: A value that can also be `None`.
- `Union`: A value that can have multiple types.

### Example

```python
def add(a: int, b: int) -> int:
    return a + b


result: int = add(10, 20)

print(result)
```

**Output:**
```text
30
```

### Type Hints with Collections

```python
names: list[str] = ["Arun", "John", "Sam"]

marks: dict[str, int] = {
    "Arun": 90,
    "John": 85
}
```

### Optional and Union Types

```python
def get_name(name: str | None) -> str:
    if name is None:
        return "Unknown"

    return name
```

**Note:** Type hints do not automatically enforce data types at runtime. They mainly help developers and static type-checking tools.

---

## 4. Quick Revision

| Concept | Purpose |
|---|---|
| `try` | Test code for errors |
| `except` | Handle exceptions |
| `else` | Run when no exception occurs |
| `finally` | Always execute cleanup code |
| `raise` | Manually raise an exception |
| `with` | Manage resources |
| `__enter__()` | Enter context |
| `__exit__()` | Exit context |
| `@contextmanager` | Create a context manager |
| Type Hints | Specify expected data types |
| `Optional` | Allow a value to be `None` |
| `Union` | Allow multiple possible types |

---
