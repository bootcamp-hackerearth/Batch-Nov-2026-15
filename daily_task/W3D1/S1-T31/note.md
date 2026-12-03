# Python Inheritance & Method Overriding

## Part 1: Core Ideas

| Term                | Meaning                                                  |
|---------------------|----------------------------------------------------------|
| Inheritance         | A child class reuses the attributes and methods of a parent class |
| Parent (base) class | The class being inherited from                           |
| Child (derived) class | The class that inherits                                |
| Method overriding   | Child redefines a method that the parent already has     |
| `super()`           | Calls the parent class's version of a method             |

**"Is-a" rule:** use inheritance only when the child *is a* type of the parent (Dog is an Animal). If it only *has a* part (Car has an Engine), use composition instead.

---

## Part 2: Basic Inheritance

```python
class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return "Some sound"

    def info(self):
        return f"I am {self.name}"

class Dog(Animal):               # Dog inherits from Animal
    pass

d = Dog("Tommy")
print(d.info())                  # inherited method
print(d.speak())                 # inherited method
```

---

## Part 3: Method Overriding

The child defines a method with the **same name** as the parent's. Python uses the child's version.

```python
class Dog(Animal):
    def speak(self):             # overrides Animal.speak
        return "Woof"

class Cat(Animal):
    def speak(self):
        return "Meow"

for pet in [Dog("Tommy"), Cat("Kitty"), Animal("Generic")]:
    print(pet.name, "says", pet.speak())
```

---

## Part 4: Using `super()`

### In the constructor
```python
class Dog(Animal):
    def __init__(self, name, breed):
        super().__init__(name)   # set up the parent part first
        self.breed = breed       # then add child-only data
```

### Extending a method (not replacing it fully)
```python
class Dog(Animal):
    def info(self):
        base = super().info()    # reuse parent's result
        return f"{base}, a {self.breed}"
```

If the child defines `__init__` and skips `super().__init__()`, the parent's attributes are never set.

---

## Part 5: Types of Inheritance

| Type         | Example                                  | Meaning                         |
|--------------|------------------------------------------|---------------------------------|
| Single       | `class B(A)`                             | One parent                      |
| Multilevel   | `class C(B)`, `class B(A)`               | Chain of parents                |
| Hierarchical | `class B(A)`, `class C(A)`               | Many children, one parent       |
| Multiple     | `class C(A, B)`                          | Two or more parents             |

```python
class Vehicle:
    def move(self):
        return "Moving"

class Car(Vehicle):              # single
    pass

class ElectricCar(Car):          # multilevel
    pass
```

### Multiple inheritance and MRO
```python
class A:
    def hello(self): return "A"

class B:
    def hello(self): return "B"

class C(A, B):
    pass

print(C().hello())               # A (left parent wins)
print(C.__mro__)                 # order Python searches
```

**MRO (Method Resolution Order):** the order Python checks classes for a method. It goes child first, then parents left to right.

---

## Part 6: Useful Built-in Functions

```python
d = Dog("Tommy", "Lab")
print(isinstance(d, Dog))        # True
print(isinstance(d, Animal))     # True (child is also a parent type)
print(issubclass(Dog, Animal))   # True
print(Dog.__mro__)               # lookup order
print(Dog.__bases__)             # direct parents
```

---

## Part 7: Overriding Dunder Methods

```python
class Animal:
    def __init__(self, name):
        self.name = name

    def __str__(self):
        return f"Animal({self.name})"

class Dog(Animal):
    def __str__(self):
        return f"Dog({self.name})"

print(Dog("Tommy"))              # Dog(Tommy)
```

---

## Part 8: Polymorphism with Overriding

```python
class Employee:
    def __init__(self, name, salary):
        self.name = name
        self.salary = salary

    def pay(self):
        return self.salary

class Manager(Employee):
    def pay(self):
        return self.salary + 5000    # bonus

class Intern(Employee):
    def pay(self):
        return self.salary * 0.5

staff = [Employee("A", 30000), Manager("B", 50000), Intern("C", 20000)]
for s in staff:
    print(s.name, s.pay())           # one call, different behaviour
```

---

## Quick Comparison

| Concept               | One-line summary                                |
|-----------------------|-------------------------------------------------|
| Inheritance           | Child gets parent's attributes and methods      |
| Overriding            | Child replaces a parent method                  |
| `super()`             | Call the parent's version                       |
| Overloading           | Not supported in Python the same way (last definition wins) |
| MRO                   | Order Python searches for methods               |

---
