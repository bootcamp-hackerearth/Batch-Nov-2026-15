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
    def sound