# W2D3 [Week 2, Day 3] — Object-Oriented Programming (`OOP`) Revision Notes (`S1-T22` [Sprint 1, Task 22])

## 1. Class, Object & Constructor
- **Class (`class`):** A blueprint or template that groups data (attributes) and actions (methods).
- **Object:** A real item created from a class (for example, `lot1 = Lot("LOT-01", 100)`).
- **`__init__` & `self`:** `__init__` runs automatically when creating an object; `self` refers to that specific object.
- **`__str__`:** Controls what `print(obj)` displays so output is clean and readable.
- **`@staticmethod`:** A helper method inside a class that does not need `self` or class data.

## 2. The 4 Pillars of `OOP` [Object-Oriented Programming]
- **1. Encapsulation (Data Protection):**
  - Hides internal data using `_protected` or `__private` attributes and controls edits with `@property` getters and setters (for example, blocking negative quantities).
- **2. Inheritance (Code Reuse):**
  - A child class inherits attributes and methods from a parent class using `class Child(Parent):` and `super().__init__()`.
- **3. Polymorphism (Same Method, Different Behavior):**
  - Different classes define the same method name (such as `.describe()` or `.validate()`), and each class runs its own version.
- **4. Abstraction (Enforcing a Blueprint):**
  - Uses `ABC` [Abstract Base Class] and `@abstractmethod` to define required methods that every child class must implement.

## 3. Project Connection (`MFG-CP-03` [Manufacturing Capstone Project #03])
- A base `BaseLot` class holds common fields (`lot_id`, `item_id`, `qty`, `status`), while `RawMaterialLot` and `FinishedLot` inherit from it and add their own specific fields (`supplier_id` vs `serial_no`).