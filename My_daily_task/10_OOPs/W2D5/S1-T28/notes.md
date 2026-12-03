# OOP Pillars, Modules & Virtual Environments

## OOP Pillars

### 1. Encapsulation
- Bundles data and methods inside a class.
- Helps protect object data and control access.
- Example: Keeping a bank account balance inside a class and updating it through methods.

```python
class BankAccount:
    def __init__(self):
        self.balance = 1000
```

### 2. Abstraction
- Hides implementation details and shows only essential features.
- Users interact with methods without knowing internal logic.

Example:
```python
account.withdraw(500)
```

### 3. Inheritance
- Allows one class to inherit properties and methods from another class.
- Promotes code reuse.

```python
class Product:
    pass

class Lot(Product):
    pass
```

### 4. Polymorphism
- Same method name can behave differently for different classes.

```python
class Lot:
    def display(self):
        print("Lot Details")

class Serial:
    def display(self):
        print("Serial Details")
```

---

## Real-Time Project Usage

### Encapsulation
- Protect lot quantity and status data.

### Abstraction
- Users call methods like `consume()`, `split()`, or `merge()` without knowing internal calculations.

### Inheritance
- Common attributes can be inherited by Lot, Serial, and Shipment classes.

### Polymorphism
- Different classes can implement their own `display()` or `trace()` methods.

---

# Modules

## What is a Module?
- A module is a Python file containing code such as functions, classes, and variables.
- Helps organize large projects into smaller files.

Example:

### math_utils.py

```python
def add(a, b):
    return a + b
```

### main.py

```python
from math_utils import add

print(add(5, 3))
```

### Advantages
- Improves code organization.
- Encourages code reuse.
- Makes maintenance easier.

---

## Modules in Production Traceability Project

Example structure:

```text
production_traceability_lot_genealogy/

lots/
    lot.py

serials/
    serial.py

shipments/
    ship.py

trace/
    traceback.py

config.py
main.py
```

Each file acts as a module with a specific responsibility.

---

# Virtual Environments

## What is a Virtual Environment?

- A virtual environment is an isolated Python environment.
- Keeps project dependencies separate from other projects.
- Prevents package version conflicts.

---

## Create a Virtual Environment

```bash
python -m venv venv
```

## Activate Virtual Environment

### Windows

```bash
venv\Scripts\activate
```

### Linux / Mac

```bash
source venv/bin/activate
```

---

## Install Packages

```bash
pip install pytest
```

---

## View Installed Packages

```bash
pip list
```

---

## Export Requirements

```bash
pip freeze > requirements.txt
```

---

## Install from Requirements

```bash
pip install -r requirements.txt
```

---

## Deactivate Environment

```bash
deactivate
```

---

# Key Terms Learned

- OOP
- Encapsulation
- Abstraction
- Inheritance
- Polymorphism
- Module
- Import
- Virtual Environment
- venv
- requirements.txt
- pip

---