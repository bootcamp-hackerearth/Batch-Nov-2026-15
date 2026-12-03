# OOP Pillars, Modules & Virtual Environments

## Part 1: The Four OOP Pillars

| Pillar        | Meaning                                              | Python tool                    |
|---------------|------------------------------------------------------|--------------------------------|
| Encapsulation | Bundle data and methods, control access to data      | `_name`, `__name`, `@property` |
| Inheritance   | A child class reuses a parent class                  | `class Child(Parent)`, `super()`|
| Polymorphism  | Same method name, different behaviour per class      | Method overriding, duck typing |
| Abstraction   | Hide details, expose only what is needed             | `abc` module, `@abstractmethod`|

---

### 1. Encapsulation
```python
class Account:
    def __init__(self, balance):
        self.__balance = balance         # private-ish

    @property
    def balance(self):
        return self.__balance

    def deposit(self, amount):
        if amount > 0:
            self.__balance += amount
```
Outside code uses `deposit()` and `balance`, not the raw variable.

### 2. Inheritance
```python
class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return "Some sound"

class Dog(Animal):
    def __init__(self, name, breed):
        super().__init__(name)           # call the parent constructor
        self.breed = breed

    def speak(self):                     # override
        return "Woof"

d = Dog("Tommy", "Labrador")
print(d.name, d.speak())
print(isinstance(d, Animal))             # True
print(issubclass(Dog, Animal))           # True
```

| Type          | Example                                   |
|---------------|-------------------------------------------|
| Single        | `class B(A)`                              |
| Multiple      | `class C(A, B)`                           |
| Multilevel    | `class C(B)`, `class B(A)`                |

`ClassName.__mro__` shows the order Python searches for methods (Method Resolution Order).

### 3. Polymorphism
```python
class Cat(Animal):
    def speak(self):
        return "Meow"

for pet in [Dog("Tommy", "Lab"), Cat("Kitty")]:
    print(pet.speak())                   # same call, different result
```

**Duck typing:** if an object has the method you need, Python doesn't care about its class.

### 4. Abstraction
```python
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self):
        pass

class Square(Shape):
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side ** 2

# Shape()          -> TypeError: can't instantiate abstract class
print(Square(4).area())
```
A class with an `@abstractmethod` can't be instantiated. Child classes **must** implement it.

---

## Part 2: Modules & Packages

A **module** is a single `.py` file. A **package** is a folder of modules with an `__init__.py` file.

```
project/
├── main.py
└── utils/
    ├── __init__.py
    ├── math_tools.py
    └── text_tools.py
```

### Importing
```python
import math                              # whole module
from math import sqrt, pi                # specific names
from math import sqrt as square_root     # alias
import utils.math_tools as mt            # from your own package
from utils.text_tools import clean       # specific function
```

### Creating your own module
```python
# math_tools.py
def add(a, b):
    return a + b

if __name__ == "__main__":               # runs only when executed directly
    print(add(2, 3))
```

`__name__ == "__main__"` is true when you run the file directly and false when it is imported.

### Useful built-in modules
| Module        | Use                           |
|---------------|-------------------------------|
| `math`        | Maths functions               |
| `random`      | Random numbers                |
| `datetime`    | Dates and times               |
| `os`, `pathlib`| Files and folders            |
| `json`        | Read and write JSON           |
| `collections` | Counter, defaultdict, deque   |

---

## Part 3: Virtual Environments

A **virtual environment** is an isolated Python setup for one project. Each project gets its own packages and versions, so projects don't conflict.

### Why use one?
- Project A needs `requests 2.25`, Project B needs `requests 2.31`
- Keeps your global Python clean
- Makes a project easy to share and reproduce

### Commands (Windows PowerShell)
```powershell
python -m venv venv                      # create
venv\Scripts\Activate.ps1                # activate
pip install requests                     # install a package
pip list                                 # see installed packages
pip freeze > requirements.txt            # save packages
pip install -r requirements.txt          # install from file
deactivate                               # leave the environment
```

### Commands (Mac / Linux)
```bash
python3 -m venv venv
source venv/bin/activate
```

When activated, your prompt shows `(venv)`.

### If PowerShell blocks activation
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### Add to `.gitignore`
```
venv/
__pycache__/
*.pyc
```
Never commit the `venv` folder. Commit `requirements.txt` instead.

---

## Quick Comparison

| Concept        | One-line summary                                  |
|----------------|---------------------------------------------------|
| Encapsulation  | Protect data behind methods                       |
| Inheritance    | Child reuses parent code                          |
| Polymorphism   | One interface, many behaviours                    |
| Abstraction    | Define what to do, not how                        |
| Module         | One `.py` file                                    |
| Package        | Folder of modules with `__init__.py`              |
| venv           | Isolated environment per project                  |
| requirements.txt | List of packages needed by the project         |

---

## Handy Tips
- Use `super()` instead of calling the parent class by name
- Prefer composition ("has a") over inheritance ("is a") when the relationship isn't truly "is a"
- Use `if __name__ == "__main__":` in every runnable module
- Create one virtual environment per project
- Run `pip freeze > requirements.txt` after installing new packages
- Use `python -m pip` to be sure you use the right Python

## Common Mistakes
- Forgetting `super().__init__()` in the child constructor
- Forgetting to implement all abstract methods (raises `TypeError`)
- Naming your file the same as a built-in module (e.g. `random.py`), which breaks imports
- Circular imports (A imports B and B imports A)
- Installing packages globally by forgetting to activate the venv
- Committing the `venv` folder to Git
