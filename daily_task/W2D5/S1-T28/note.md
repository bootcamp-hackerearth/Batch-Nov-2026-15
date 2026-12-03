# S1-T28 – OOP Pillars, Modules & Virtual Environments

## 1. Object-Oriented Programming (OOP)

Object-Oriented Programming is a programming approach in which we organise code using **classes and objects**.

A class acts as a blueprint, and an object is an actual instance created from that blueprint.

For example, in MFG-CP-03:

- `Lot` is a class.
- A particular material lot is an object of that class.
- `Serial` is a class.
- An individual manufactured product serial number is an object.

OOP helps us organise related data and functionality together, making large applications easier to maintain and extend.

## 2. The Four Pillars of OOP

The four main pillars are:

1. Encapsulation
2. Inheritance
3. Polymorphism
4. Abstraction

### 2.1 Encapsulation

**Meaning:** Encapsulation means keeping data and the methods that operate on that data together inside a class.

It also involves controlling how an object's data is accessed or modified.

**Why is it used?**

- Protects an object's data from invalid changes.
- Keeps related logic in one place.
- Makes the class easier to maintain.
- Allows validation before accepting changes.

**Example from MFG-CP-03:**

A `Lot` object contains quantity and status. We should not allow invalid quantities or unsupported statuses.

```python
class Lot:
    def __init__(self, lot_number, quantity):
        self.lot_number = lot_number
        self._quantity = quantity

    def update_quantity(self, new_quantity):
        if new_quantity < 0:
            raise ValueError("Quantity cannot be negative")

        self._quantity = new_quantity

    def get_quantity(self):
        return self._quantity
```

Here:

- `self._quantity` is an internal attribute.
- `_quantity` is a naming convention indicating that it is intended for internal use.
- `update_quantity()` validates the new value.
- `get_quantity()` provides controlled access.

Python also supports name mangling with double underscores, such as `__quantity`, but it does not provide absolute private access in the same way as some other languages.

**MFG-CP-03 application:** Encapsulation helps prevent invalid lot quantities and status changes from spreading through the production traceability system.

### 2.2 Inheritance

**Meaning:** Inheritance allows one class to reuse attributes and methods from another class.

The existing class is called the **parent class** or **base class**. The new class is called the **child class** or **derived class**.

**Why is it used?**

- Reduces repeated code.
- Allows related classes to share common behaviour.
- Makes extensions easier.

**Example:**

```python
class TraceRecord:
    def __init__(self, record_id, created_at):
        self.record_id = record_id
        self.created_at = created_at

    def display_id(self):
        return self.record_id


class LotRecord(TraceRecord):
    def __init__(self, record_id, created_at, lot_number):
        super().__init__(record_id, created_at)
        self.lot_number = lot_number
```

Explanation:

- `TraceRecord` is the parent class.
- `LotRecord` is the child class.
- `LotRecord` inherits `display_id()`.
- `super()` calls the parent class constructor.

**MFG-CP-03 application:** If different traceability records share common fields or behaviour, inheritance may help avoid duplication. However, we should only use it when there is a genuine parent-child relationship.

### 2.3 Polymorphism

**Meaning:** Polymorphism means that different classes can provide their own implementation of a common method.

The same method name can behave differently depending on the object.

**Why is it used?**

- Allows different object types to be handled through a common interface.
- Makes code more flexible.
- Reduces the need for repeated type-specific conditions.

**Example:**

```python
class Lot:
    def get_identifier(self):
        return "Lot record"


class Serial:
    def get_identifier(self):
        return "Serial record"


def display_record(record):
    print(record.get_identifier())


display_record(Lot())
display_record(Serial())
```

Output:

```text
Lot record
Serial record
```

The `display_record()` function does not need to know whether it receives a `Lot` or `Serial` object. It only expects the object to provide `get_identifier()`.

**MFG-CP-03 application:** Different traceability record types could implement common operations such as displaying identifiers or producing record summaries.

### 2.4 Abstraction

**Meaning:** Abstraction means hiding unnecessary implementation details and exposing only the essential functionality.

It focuses on **what an object does**, rather than how it performs the operation internally.

**Why is it used?**

- Simplifies complex systems.
- Hides implementation details.
- Defines a common structure for related classes.

Python supports abstraction through the `abc` module.

**Example:**

```python
from abc import ABC, abstractmethod


class Traceable(ABC):

    @abstractmethod
    def get_trace_details(self):
        pass


class Lot(Traceable):

    def get_trace_details(self):
        return "Lot trace details"
```

Explanation:

- `ABC` is the base class for creating abstract classes.
- `@abstractmethod` marks a method that subclasses must implement.
- `Lot` provides its own implementation.
- We cannot directly instantiate `Traceable` while it has an unimplemented abstract method.

**MFG-CP-03 application:** An abstract traceability interface could define operations that different record types must support, while each class implements the actual details.

## 3. Comparison of the Four OOP Pillars

| Pillar | Main idea | Simple example |
|---|---|---|
| Encapsulation | Protect and organise data | Validate a lot's quantity |
| Inheritance | Reuse parent-class functionality | LotRecord inherits TraceRecord |
| Polymorphism | Same interface, different behaviour | Lot and Serial implement the same method |
| Abstraction | Hide implementation details | Abstract Traceable class |

**Easy way to remember:**

- Encapsulation – Protect data.
- Inheritance – Reuse code.
- Polymorphism – Different behaviours through a common interface.
- Abstraction – Hide unnecessary details.

## 4. Python Modules

A **module** is a Python file containing reusable code.

A module can contain:

- Variables
- Functions
- Classes
- Imports
- Executable statements

For example, our project already contains modules such as:

```text
traceability/
    lots/
        lot.py
    serials/
        serial.py
    production/
        production_order.py
```

Each `.py` file is a Python module.

### 4.1 Why do we use modules?

- Separate code based on functionality.
- Avoid writing everything in one large file.
- Reuse classes and functions.
- Make debugging and testing easier.
- Improve project organisation.

### 4.2 Importing a module

Suppose we have this file:

`calculator.py`

```python
def add(a, b):
    return a + b
```

We can import it into another Python file:

```python
import calculator

result = calculator.add(10, 20)

print(result)
```

Output:

```text
30
```

### 4.3 Different ways to import

**Import the complete module:**

```python
import calculator

calculator.add(10, 20)
```

**Import a specific function:**

```python
from calculator import add

add(10, 20)
```

**Import using an alias:**

```python
import calculator as calc

calc.add(10, 20)
```

**Import multiple items:**

```python
from calculator import add, subtract
```

Avoid `from module import *` in normal project code because it can make it difficult to identify where names came from.

## 5. Python Packages

A **package** is a way of organising related Python modules into directories.

For example:

```text
traceability/
    __init__.py
    lots/
        __init__.py
        lot.py
    serials/
        __init__.py
        serial.py
    production/
        __init__.py
        production_order.py
```

Here:

- `traceability` is the main package.
- `lots`, `serials`, and `production` are subpackages.
- `lot.py`, `serial.py`, and `production_order.py` are modules.
- `__init__.py` can mark a directory as a regular Python package and can contain package initialisation code.

Modern Python also supports namespace packages without `__init__.py`, but many projects use `__init__.py` for explicit package organisation.

### 5.1 Importing from our project

For example:

```python
from traceability.lots.lot import Lot

from traceability.serials.serial import Serial
```

This means:

- Start from the `traceability` package.
- Enter the relevant subpackage.
- Import the required class from its module.

### 5.2 Module vs Package

| Module | Package |
|---|---|
| Usually a single Python file | A directory organising modules |
| Contains classes and functions | Contains related modules and possibly subpackages |
| Example: `lot.py` | Example: `traceability.lots` |

## 6. The `__init__.py` File

`__init__.py` is a special Python file commonly used inside package directories.

It can:

- Mark a directory as a regular package.
- Run package initialisation code.
- Expose selected classes or functions for convenient imports.

Example:

```text
traceability/
    __init__.py
    lots/
        __init__.py
        lot.py
```

The `lots/__init__.py` file could contain:

```python
from .lot import Lot
```

This allows:

```python
from traceability.lots import Lot
```

instead of:

```python
from traceability.lots.lot import Lot
```

For our project, explicit imports are useful because they make dependencies clear.

## 7. Python Virtual Environments

A **virtual environment** is an isolated Python environment for a particular project.

It allows each project to maintain its own installed packages and dependencies.

For example:

- Project A may require Flask 2.x.
- Project B may require Flask 3.x.
- Both projects can use different versions without interfering with each other.

### 7.1 Why do we need virtual environments?

- Avoid dependency conflicts.
- Keep project dependencies isolated.
- Make the project easier to reproduce on another computer.
- Prevent unnecessary installation of packages globally.
- Keep development environments organised.

### 7.2 Creating a virtual environment

From the project directory:

```powershell
python -m venv .venv
```

Explanation:

- `python` runs the Python interpreter.
- `-m venv` runs Python's built-in virtual environment module.
- `.venv` is the directory where the environment is created.

### 7.3 Activating the virtual environment in Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
```

After activation, the terminal usually displays:

```text
(.venv) PS C:\project\...
```

The `(.venv)` prefix indicates that the virtual environment is active.

If PowerShell blocks the activation script, use the approved execution-policy approach for your machine or activate the environment through another supported terminal. Do not change system-wide security settings unnecessarily.

### 7.4 Installing packages

After activation:

```powershell
python -m pip install pytest
```

This installs `pytest` into the active virtual environment.

To install a package such as `python-dotenv`:

```powershell
python -m pip install python-dotenv
```

### 7.5 Checking installed packages

```powershell
python -m pip list
```

This displays the packages installed in the active environment.

### 7.6 Saving dependencies in `requirements.txt`

To record installed dependencies:

```powershell
python -m pip freeze > requirements.txt
```

Example contents:

```text
pytest==8.0.0
python-dotenv==1.0.1
```

The actual versions depend on what is installed.

Another developer can install the listed dependencies using:

```powershell
python -m pip install -r requirements.txt
```

### 7.7 Deactivating the virtual environment

```powershell
deactivate
```

This returns the terminal to the normal Python environment.

### 7.8 Virtual environment and Git

The `.venv` directory should normally **not** be pushed to Git.

Add this to `.gitignore`:

```gitignore
.venv/
__pycache__/
*.py[cod]
.env
```

Keep `requirements.txt` in Git so that other developers can recreate the environment.

## 8. How These Concepts Fit into MFG-CP-03

Our Production Traceability & Lot Genealogy project already uses OOP and Python packages.

Example project structure:

```text
production_traceability_lot_genealogy/
│
├── traceability/
│   ├── lots/
│   │   └── lot.py
│   │
│   ├── serials/
│   │   ├── serial.py
│   │   └── check_digit.py
│   │
│   ├── production/
│   │   └── production_order.py
│   │
│   └── trace/
│       ├── genealogy_link.py
│       ├── backward.py
│       └── forward.py
│
├── tests/
│
├── requirements.txt
├── .gitignore
└── README.md
```

### Practical example: Creating a Lot object

```python
from datetime import datetime

from traceability.lots.lot import Lot


lot = Lot(
    lot_id=101,
    item_id=501,
    lot_number="LOT-2026-001",
    quantity=500,
    unit="pcs",
    status="available",
    supplier_id=10,
    supplier_lot_no="SUP-LOT-55",
    received_at=datetime.now(),
)

print(lot.lot_number)
print(lot.quantity)
print(lot.status)
```

What happens here?

1. We import the `Lot` class from its module.
2. We create a `Lot` object.
3. The constructor assigns the supplied values.
4. Its validation logic checks the object during initialisation.
5. We can access the object's attributes after successful creation.

This example connects OOP, modules, packages, and the existing MFG-CP-03 project structure.

## 9. Important Terms to Remember

| Term | Meaning |
|---|---|
| Class | Blueprint for creating objects |
| Object | Instance of a class |
| Encapsulation | Keeping data and related methods together with controlled access |
| Inheritance | Reusing functionality from another class |
| Polymorphism | Different implementations of a common interface |
| Abstraction | Hiding implementation details |
| Module | A Python file containing reusable code |
| Package | A directory organising related modules |
| Import | Making code from another module available |
| `__init__.py` | Package initialisation file |
| Virtual environment | Isolated Python environment |
| `venv` | Python's built-in virtual environment module |
| `pip` | Python package installer |
| `requirements.txt` | File listing project dependencies |
| `.gitignore` | File specifying what Git should ignore |

## 10. Five Points to Explain to the Trainer

1. OOP has four pillars: encapsulation, inheritance, polymorphism, and abstraction. They help organise, reuse, and maintain application code.
2. Encapsulation is useful for protecting production data, such as preventing negative lot quantities.
3. Python modules and packages organise project code into reusable files and directories.
4. Virtual environments isolate project dependencies and prevent package-version conflicts.
5. In MFG-CP-03, these concepts help organise Lot, Serial, ProductionOrder, and genealogy functionality into maintainable modules and packages.

## 11. Quick Revision Questions

1. What are the four pillars of OOP?
2. What is the difference between a class and an object?
3. What is encapsulation, and how can it protect lot quantities?
4. What is the purpose of inheritance?
5. What is polymorphism?
6. What is abstraction?
7. What is a Python module?
8. What is the difference between a module and a package?
9. Why is `__init__.py` used?
10. Why should we use a virtual environment?
11. What does `python -m venv .venv` do?
12. What is the purpose of `requirements.txt`?
13. Why should `.venv` normally be excluded from Git?

**Final understanding:** OOP helps us design the application, modules and packages help us organise it, and virtual environments help us manage the dependencies required to run it.