# Python Notes – Dunder (Magic) Methods

## 1. What are Dunder Methods?
- Dunder = Double Underscore (`__`).
- Special methods in Python with double underscores at the beginning and end.
- They allow objects to work with built-in Python operations.
- Also called Magic Methods.

Example: `__init__`, `__str__`, `__len__`.

## 2. Common Dunder Methods

| Method | Purpose |
|---|---|
| `__init__()` | Initializes an object |
| `__str__()` | Returns a user-friendly string |
| `__repr__()` | Returns a developer-friendly representation |
| `__len__()` | Defines behaviour of `len()` |
| `__eq__()` | Defines equality (`==`) |
| `__lt__()` | Defines less than (`<`) |
| `__add__()` | Defines addition (`+`) |
| `__getitem__()` | Enables indexing (`obj[key]`) |
| `__contains__()` | Defines membership (`in`) |

## 3. Important Methods

### `__str__()`
- Controls what gets displayed when we use `print(object)`.
- Intended for users.

### `__repr__()`
- Provides a clear representation of an object.
- Mainly useful for debugging.

### `__len__()`
- Customizes the behaviour of `len()`.

### `__eq__()`
- Allows comparison between two objects using `==`.

### `__add__()`
- Defines what happens when two objects are added using `+`.

## 4. Example

```python
class Lot:
    def __init__(self, lot_id, quantity):
        self.lot_id = lot_id
        self.quantity = quantity

    def __str__(self):
        return f"Lot {self.lot_id}: {self.quantity} units"

    def __repr__(self):
        return f"Lot(lot_id={self.lot_id!r}, quantity={self.quantity!r})"

    def __len__(self):
        return self.quantity


lot1 = Lot("L101", 50)

print(lot1)
print(repr(lot1))
print(len(lot1))
```

## 5. Why are Dunder Methods Useful?
- Make custom objects behave like built-in Python objects.
- Improve readability.
- Make debugging easier.
- Allow operator overloading.
- Help define custom object behaviour.

## 6. Real-World Application – Lot Genealogy
In