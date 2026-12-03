# Inheritance & Method Overriding

## 1. Inheritance

- Inheritance allows a child class to reuse the properties and methods of a parent class.
- It improves code reusability.

### Example

```python
class Lot:
    def display(self):
        print("Lot details")


class RawMaterialLot(Lot):
    pass


obj = RawMaterialLot()
obj.display()
```

**Output:** `Lot details`

## 2. Method Overriding

- Method overriding occurs when a child class provides its own implementation of a parent class method.
- It helps customize inherited behavior.

### Example

```python
class Lot:
    def get_status(self):
        print("Lot is available")


class ConsumedLot(Lot):
    def get_status(self):
        print("Lot is consumed")


obj = ConsumedLot()
obj.get_status()
```

**Output:** `Lot is consumed`

## 3. Using super()

- `super()` is used to call a parent class method or constructor.

### Example

```python
class Production:
    def process(self):
        print("Production started")


class Assembly(Production):
    def process(self):
        super().process()
        print("Assembly completed")


obj = Assembly()
obj.process()
```

**Output:**
```text
Production started
Assembly completed
```
