## Exceptions, Context Managers & Type Hints

### Exceptions

#### What is it?
Exceptions are errors that occur during program execution.

#### Why use it?
- Prevent program crashes
- Handle unexpected situations gracefully

#### Example

```python
try:
    result = 10 / 0
except ZeroDivisionError:
    print("Cannot divide by zero")
```

#### Real-Time Use Cases
- File handling
- API calls
- User input validation

---

## Context Managers

#### What is it?
Context managers automatically manage resources using the `with` statement.

#### Why use it?
- Automatically closes files
- Cleaner and safer code

#### Example

```python
with open("file.txt", "r") as file:
    data = file.read()
```

#### Real-Time Use Cases
- File operations
- Database connections
- Network resources

---

## Type Hints

#### What is it?
Type hints specify expected data types for variables, parameters, and return values.

#### Why use it?
- Improves code readability
- Helps detect errors early
- Better IDE support

#### Example

```python
def greet(name: str) -> str:
    return f"Hello {name}"
```

#### Common Types

```python
str
int
float
bool
list[str]
dict[str, int]
```

---