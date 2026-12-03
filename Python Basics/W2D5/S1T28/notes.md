# Python – OOP Pillars, Modules & Virtual Environments

## 1. Four Pillars of OOP

### 1. Encapsulation
- Bundling data (attributes) and methods inside a class.
- Controls how data is accessed or modified.
- Python uses naming conventions like `_name` and name mangling with `__name`.

```python
class BankAccount:
    def __init__(self, balance):
        self.__balance = balance
```

### 2. Inheritance
- One class can reuse properties and methods of another class.
- Reduces code duplication.

```python
class Animal:
    def speak(self):
        print("Animal speaks")

class Dog(Animal):
    pass

d = Dog()
d.speak()
```

- `Animal` = Parent class
- `Dog` = Child class

### 3. Polymorphism
- Same method name/interface can produce different behaviours.
- Different classes can implement the same method differently.

```python
class Dog:
    def sound(self):
        print("Bark")

class Cat:
    def sound(self):
        print("Meow")

for animal in [Dog(), Cat()]:
    animal.sound()
```

### 4. Abstraction
- Hides implementation details and exposes essential functionality.
- Python supports abstraction through the `abc` module.

```python
from abc import ABC, abstractmethod

class Vehicle(ABC):

    @abstractmethod
    def start(self):
        pass
```

- Abstract classes cannot be instantiated while they contain unimplemented abstract methods.

---

## 2. Modules in Python

- A module is a Python file (`.py`) containing reusable code.
- Helps organize code into separate files.
- Can contain functions, classes and variables.

Example:

**calculator.py**
```python
def add(a, b):
    return a + b
```

**main.py**
```python
from calculator import add

print(add(10, 20))
```

### Types of modules
- Built-in: `math`, `os`, `sys`, `datetime`
- User-defined: Modules created by us.
- Third-party: `requests`, `flask`, `numpy`

### Common import styles

```python
import math
from math import sqrt
import math as m
```

### `__name__ == "__main__"`
- Checks whether a file is executed directly or imported.
- Used to prevent test or demo code from running during imports.

```python
if __name__ == "__main__":
    print("Executed directly")
```

---

## 3. Virtual Environments

- An isolated Python environment for a project.
- Keeps project dependencies separate.
- Prevents package version conflicts between projects.

### Creating an environment

```bash
python -m venv venv
```

### Activating (Windows CMD)

```bash
venv\Scripts\activate
```

### Activating (Git Bash)

```bash
source venv/Scripts/activate
```

### Installing packages

```bash
pip install flask
```

### Checking installed packages

```bash
pip list
```

### Saving dependencies

```bash
pip freeze > requirements.txt
```

### Installing dependencies from file

```bash
pip install -r requirements.txt
```

### Deactivating

```bash
deactivate
```

---

## 4. Important Terms

| Term | Meaning |
|---|---|
| Encapsulation | Bundling and controlling data |
| Inheritance | Reusing parent class functionality |
| Polymorphism | Same interface, different behaviour |
| Abstraction | Hiding implementation details |
| Module | A reusable Python file |
| Package | A collection of related modules |
| Import | Bringing code from another module |
| venv | Isolated Python environment |
| pip | Python package installer |
| requirements.txt | List of project dependencies |

---

## 5. Production Tracer Connection

- **Encapsulation:** Keep lot data and related operations inside the `Lot` class.
- **Inheritance:** Create specialized lot classes from a common base class if needed.
- **Polymorphism:** Different item types can implement their own validation behaviour.
- **Abstraction:** Expose simple operations while hiding database implementation details.
- **Modules:** Separate `lot.py`, `production_order.py`, and `database.py`.
- **Virtual environment:** Keep Flask and other project dependencies isolated.

### Quick Revision

- Encapsulation = Protect and organize data.
- Inheritance = Reuse code.
- Polymorphism = Different behaviours, common interface.
- Abstraction = Hide complexity.
- Module = One `.py` file.
- Package = Group of related modules.
- Virtual environment = Isolated project setup.
- `requirements.txt` = Dependency list.