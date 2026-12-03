# S1-T25 – Classes & Objects (OOP Introduction)

## 1. Introduction to Object-Oriented Programming

Object-Oriented Programming (OOP) is a programming approach where we organize code using **classes and objects**.

Instead of writing all program logic as separate variables and functions, OOP allows us to group related data and operations together.

For example, in a manufacturing system, we work with:
- Production orders
- Raw material lots
- Product serial numbers
- Shipments
- Customers

Each of these entities has its own information and operations. OOP helps us represent them in Python.

### Why do we use OOP?

1. **Organization:** Related data and functions are grouped together.
2. **Reusability:** A class can be used to create multiple objects.
3. **Maintainability:** Code becomes easier to understand and update.
4. **Real-world modelling:** Software entities can represent real-world objects.
5. **Scalability:** New features can be added without placing everything in one large function.

---

## 2. What is a Class?

A class is a blueprint or template used to create objects.

It defines:
- What information an object should contain.
- What operations the object can perform.

### Example

```python
class ProductionOrder:
    pass
```

Here:
- `class` is the Python keyword used to define a class.
- `ProductionOrder` is the class name.
- `pass` indicates that the class is currently empty.

A class itself is not an individual production order. It describes the structure that production-order objects will follow.

---

## 3. What is an Object?

An object is an individual instance of a class.

If `ProductionOrder` is a blueprint, individual production orders such as PO101 and PO102 are objects created from that blueprint.

### Example

```python
class ProductionOrder:
    pass


order1 = ProductionOrder()
order2 = ProductionOrder()

print(order1)
print(order2)
```

Here:
- `ProductionOrder` is the class.
- `order1` and `order2` are objects.
- `ProductionOrder()` creates a new object.

Both objects belong to the same class, but they are separate instances.

---

## 4. Attributes – Data Inside Objects

Attributes are variables that store information about an object.

For example, a production order may have:
- Production order ID
- Item ID
- Planned quantity
- Good quantity

These values describe the object.

### Example

```python
class ProductionOrder:
    pass


order1 = ProductionOrder()

order1.po_id = 101
order1.item_id = 201
order1.qty_planned = 500

print(order1.po_id)
print(order1.item_id)
print(order1.qty_planned)
```

Output:

```text
101
201
500
```

Python allows attributes to be assigned dynamically like this. However, in structured applications, we normally define them using a constructor or a dataclass.

---

## 5. The Constructor – `__init__()`

A constructor initializes an object when it is created.

In Python, `__init__()` is the initialization method that runs automatically after a new instance is created.

It allows us to assign initial values to an object's attributes.

### Example

```python
class ProductionOrder:

    def __init__(self, po_id, item_id, qty_planned):
        self.po_id = po_id
        self.item_id = item_id
        self.qty_planned = qty_planned


order1 = ProductionOrder(101, 201, 500)

print(order1.po_id)
print(order1.item_id)
print(order1.qty_planned)
```

Output:

```text
101
201
500
```

### Understanding `self`

`self` refers to the current object.

For example:

```python
self.po_id = po_id
```

- `self.po_id` is the attribute belonging to the object.
- `po_id` is the value received by the constructor.

When we create:

```python
order1 = ProductionOrder(101, 201, 500)
```

Python initializes `order1` and stores the supplied values in that object.

**Important:** `self` is not a Python keyword, but it is the standard naming convention for the first parameter of instance methods.

---

## 6. Methods – Functions Inside Classes

A method is a function defined inside a class.

Methods describe what an object can do.

For example, a production order might:
- Display its details.
- Calculate its remaining quantity.
- Check whether production is complete.

### Example

```python
class ProductionOrder:

    def __init__(self, po_id, qty_planned, qty_good):
        self.po_id = po_id
        self.qty_planned = qty_planned
        self.qty_good = qty_good

    def remaining_quantity(self):
        return self.qty_planned - self.qty_good

    def display_details(self):
        print("Production Order:", self.po_id)
        print("Planned Quantity:", self.qty_planned)
        print("Good Quantity:", self.qty_good)


order1 = ProductionOrder(101, 500, 350)

order1.display_details()

print("Remaining:", order1.remaining_quantity())
```

Output:

```text
Production Order: 101
Planned Quantity: 500
Good Quantity: 350
Remaining: 150
```

Here:
- `remaining_quantity()` calculates the remaining quantity.
- `display_details()` displays the object's information.
- Both methods use `self` to access the current object's attributes.

---

## 7. Instance Attributes and Class Attributes

Python classes can contain two common types of attributes.

### Instance Attributes

Instance attributes belong to individual objects.

Each object can have different values.

```python
class ProductionOrder:

    def __init__(self, po_id):
        self.po_id = po_id


order1 = ProductionOrder(101)
order2 = ProductionOrder(102)

print(order1.po_id)
print(order2.po_id)
```

Output:

```text
101
102
```

Each object stores its own production order ID.

### Class Attributes

Class attributes are defined directly inside the class and are shared through the class unless an instance overrides them.

```python
class ProductionOrder:

    system_name = "MFG-CP-03"

    def __init__(self, po_id):
        self.po_id = po_id


order1 = ProductionOrder(101)
order2 = ProductionOrder(102)

print(order1.system_name)
print(order2.system_name)
print(ProductionOrder.system_name)
```

Output:

```text
MFG-CP-03
MFG-CP-03
MFG-CP-03
```

The system name is common to both objects, so it is suitable as a class attribute in this example.

---

## 8. Creating Multiple Objects from One Class

One of the main advantages of classes is that we can create many objects using the same structure.

```python
class Lot:

    def __init__(self, lot_id, lot_number, quantity, status):
        self.lot_id = lot_id
        self.lot_number = lot_number
        self.quantity = quantity
        self.status = status


lot1 = Lot(101, "LOT-001", 100, "AVAILABLE")
lot2 = Lot(102, "LOT-002", 250, "ON_HOLD")
lot3 = Lot(103, "LOT-003", 150, "AVAILABLE")


print(lot1.lot_number, lot1.quantity)
print(lot2.lot_number, lot2.quantity)
print(lot3.lot_number, lot3.quantity)
```

Each object follows the same class structure but contains different information.

This is particularly useful when a manufacturing system handles hundreds or thousands of lots.

---

## 9. Object Identity and Equality

Two objects can contain the same data but still be separate objects.

### Example

```python
class Lot:

    def __init__(self, lot_id):
        self.lot_id = lot_id


lot1 = Lot(101)
lot2 = Lot(101)

print(lot1 is lot2)
print(lot1 == lot2)
```

Output:

```text
False
False
```

Why?

- `is` checks whether two references point to the exact same object.
- `==` checks whether two objects are equal according to their equality implementation.
- Ordinary Python class instances use identity-based equality by default.

If we want objects to compare based on their attribute values, we can implement `__eq__()` or use a dataclass.

---

## 10. Python Dataclasses – Connecting OOP to MFG-CP-03

Our MFG-CP-03 project already uses dataclasses to represent manufacturing entities.

A dataclass is a Python feature that automatically generates common methods such as `__init__()` and `__repr__()`.

### Traditional class

```python
class Lot:

    def __init__(self, lot_id, lot_number, quantity):
        self.lot_id = lot_id
        self.lot_number = lot_number
        self.quantity = quantity
```

### Equivalent dataclass

```python
from dataclasses import dataclass


@dataclass
class Lot:
    lot_id: int
    lot_number: str
    quantity: float
```

We can create an object like this:

```python
lot1 = Lot(
    lot_id=101,
    lot_number="LOT-001",
    quantity=100.0
)

print(lot1)
```

Output:

```text
Lot(lot_id=101, lot_number='LOT-001', quantity=100.0)
```

### Why are dataclasses useful?

1. Less repetitive code.
2. Automatic initialization.
3. Readable object representations.
4. Automatic equality comparison based on fields by default.
5. Type annotations make the structure clearer.

A dataclass is still a class. It is simply a convenient way to define data-focused classes.

---

## 11. How OOP Is Used in MFG-CP-03

Our project already contains several classes.

| Project file | Class | Purpose |
|---|---|---|
| `lots/lot.py` | `Lot` | Represents a raw material or production lot |
| `production/production_order.py` | `ProductionOrder` | Represents a production order |
| `serials/serial.py` | `Serial` | Represents a manufactured product serial |
| `trace/genealogy_link.py` | `GenealogyLink` | Represents relationships between lots, orders and serials |
| `shipments/shipment.py` | `Shipment` | Represents a shipment |
| `shipments/shipment_line.py` | `ShipmentLine` | Represents an individual serial and lot in a shipment |

### Practical example

Imagine a manufacturing system receives two raw material lots:

```python
lot1 = Lot(
    lot_id=101,
    item_id=201,
    lot_number="RAW-001",
    quantity=100,
    unit="KG",
    status="AVAILABLE",
    supplier_id=10,
    supplier_lot_no="SUP-1001",
    received_at=datetime.now()
)
```

The object contains information about one particular lot.

The system can create additional objects from the same `Lot` class for other received materials.

These objects can then be used by other modules, such as production, genealogy and recall.

This is how OOP helps connect different parts of MFG-CP-03.

---

## 12. Important OOP Terminology

| Term | Simple meaning |
|---|---|
| Class | Blueprint for creating objects |
| Object | Individual instance of a class |
| Instance | Another name for an object created from a class |
| Attribute | Variable belonging to an object or class |
| Method | Function defined inside a class |
| Constructor | Initialization mechanism used when creating an object |
| `self` | Reference to the current object |
| Instance attribute | Attribute belonging to an individual object |
| Class attribute | Attribute defined at class level |
| Dataclass | Decorator-assisted way to create data-focused classes |

---

## 13. Common Beginner Mistakes

### Mistake 1: Forgetting `self`

Incorrect:

```python
class Lot:

    def __init__(lot_id):
        lot_id = lot_id
```

Correct:

```python
class Lot:

    def __init__(self, lot_id):
        self.lot_id = lot_id
```

### Mistake 2: Forgetting parentheses when creating an object

Incorrect:

```python
lot1 = Lot
```

Correct:

```python
lot1 = Lot(101)
```

### Mistake 3: Confusing a class with an object

`Lot` is the class. `lot1` is an object created from it.

### Mistake 4: Confusing attributes and methods

- `lot1.quantity` accesses an attribute.
- `lot1.display_details()` calls a method.

### Mistake 5: Using a mutable class attribute unintentionally

A shared list defined at class level can be modified through multiple instances. If each object needs its own list, initialize it inside `__init__()`.

---

## 14. Quick Revision Questions

1. What is a class in Python?
2. What is an object?
3. What is the difference between a class and an object?
4. What is the purpose of `__init__()`?
5. What does `self` represent?
6. What is an attribute?
7. What is a method?
8. What is the difference between instance and class attributes?
9. What is a dataclass?
10. Why does MFG-CP-03 use classes to represent lots, production orders and serials?

### Explain OOP in 5 points

1. A class is a blueprint used to create objects.
2. An object is an individual instance of a class.
3. Attributes store an object's data.
4. Methods define the operations an object can perform.
5. OOP organizes related data and functionality, making applications easier to maintain and extend.

---

## 15. Conclusion

Classes and objects are the foundation of Object-Oriented Programming in Python.

In MFG-CP-03, classes represent important manufacturing entities such as lots, production orders, serial numbers and shipments. Dataclasses help define these entities with less repetitive code.

Understanding these concepts will make it easier to work with the existing project models and build additional functionality in a structured way.