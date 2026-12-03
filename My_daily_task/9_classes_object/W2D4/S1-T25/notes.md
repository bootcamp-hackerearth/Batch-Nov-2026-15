# Classes & Objects

## What is OOP?
Object-Oriented Programming (OOP) is a way of organizing code using classes and objects.
It helps make programs reusable, structured, and easier to maintain.

## Class
- A class is a blueprint for creating objects.
- It defines attributes (data) and methods (functions).

Example:
```python
class Lot:
    pass
```

## Object
- An object is an instance of a class.
- Objects can store their own data.

Example:
```python
lot1 = Lot()
```

## Constructor (__init__)
- The constructor runs automatically when an object is created.
- Used to initialize object attributes.

Example:
```python
class Lot:
    def __init__(self, lot_number, quantity):
        self.lot_number = lot_number
        self.quantity = quantity
```

## self Keyword
- Refers to the current object.
- Used to access attributes and methods inside a class.

Example:
```python
self.quantity
```

## Instance Attributes
- Variables that belong to an object.
- Each object can have different values.

Example:
```python
lot1 = Lot("LOT001", 100)
lot2 = Lot("LOT002", 200)
```

## Methods
- Functions defined inside a class.
- Used to perform actions on object data.

Example:
```python
class Lot:
    def display(self):
        print(self.lot_number)
```

## Simple Project Example

```python
class Lot:
    def __init__(self, lot_number, quantity):
        self.lot_number = lot_number
        self.quantity = quantity

    def display(self):
        print(f"Lot: {self.lot_number}")
        print(f"Quantity: {self.quantity}")


lot1 = Lot("LOT001", 100)
lot1.display()
```

## Real-Time Use in Production Traceability Project
- Lot -> Lot details and quantity.
- Serial -> Serial number information.
- Shipment -> Shipment records.
- Order -> Production order details.
- Methods can be used for create, consume, split, merge, and trace operations.

## Key Terms Learned
- OOP
- Class
- Object
- Constructor
- __init__
- self
- Attributes
- Methods
- Instance