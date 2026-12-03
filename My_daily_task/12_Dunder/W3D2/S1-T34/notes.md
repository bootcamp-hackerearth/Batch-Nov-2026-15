# Dunder (Magic) Methods 

## Overview
Dunder methods (Double Underscore Methods) are special methods in Python that start and end with double underscores (`__`). They allow objects to define how they behave with built-in operations such as printing, comparison, addition, and object creation.

## Key Concepts

### __init__()
Called automatically when an object is created.
Used to initialize object attributes.

Example:
```python
class Student:
    def __init__(self, name):
        self.name = name
```

### __str__()
Defines the string representation of an object when printed.

Example:
```python
def __str__(self):
    return self.name
```

### __repr__()
Returns an official string representation of an object, mainly used for debugging.

Example:
```python
def __repr__(self):
    return f"Student('{self.name}')"
```

### __len__()
Returns the length of an object.

Example:
```python
def __len__(self):
    return len(self.items)
```

### __add__()
Defines behavior for the `+` operator.

Example:
```python
def __add__(self, other):
    return self.value + other.value
```

### __eq__()
Defines behavior for the `==` operator.

Example:
```python
def __eq__(self, other):
    return self.id == other.id
```

## Why Use Dunder Methods?

- Customize object behavior.
- Make classes work like built-in Python types.
- Improve code readability.
- Support operators such as `+`, `==`, and `len()`.

## Common Dunder Methods

| Method | Purpose |
|----------|-----------|
| `__init__` | Object initialization |
| `__str__` | User-friendly string output |
| `__repr__` | Debug representation |
| `__len__` | Returns length |
| `__add__` | Addition operator |
| `__eq__` | Equality comparison |

