# S1-T34 – Dunder (Magic) Methods
## W3D2 – Foundation / Learning Task

## 1. Introduction to Dunder (Magic) Methods

Dunder (short for **double underscore**) methods—also called **magic methods** or **special methods**—are built-in methods in Python whose names start and end with two underscores, such as `__init__`, `__str__`, `__repr__`, and `__eq__`.

Rather than calling these methods directly in everyday code, Python invokes them automatically behind the scenes when standard syntax, operators, or built-in functions (`print()`, `==`, `<`, `+`, `len()`, `in`, `for`) are used on an object.

### Why are dunder methods used?

- Pythonic integration: allows custom classes to behave like built-in Python types.
- Readable output: replaces generic memory-address strings with meaningful object descriptions.
- Natural operators: lets value objects support comparisons (`==`, `<`) and arithmetic (`+`, `-`, `*`).
- Clean iteration: enables custom containers to work directly with `len()`, `in`, and `for` loops.

### Example

In a manufacturing traceability system, printing a `Lot` object without dunder methods displays `<Lot object at 0x000001...>`. Defining `__str__` and `__repr__` makes logs, trace outputs, and debugging immediately clear.

## 2. Basic Dunder Method Syntax

```python
class LotBadge:
    def __init__(self, lot_number, quantity):
        self.lot_number = lot_number
        self.quantity = quantity

    def __str__(self):
        return f"Lot {self.lot_number} ({self.quantity} units)"


badge = LotBadge("LOT-101", 250)
print(badge)