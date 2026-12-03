# Python Classes & Objects (OOP Introduction)

## Part 1: Core Ideas

| Term       | Meaning                                                  | Example                  |
|------------|----------------------------------------------------------|--------------------------|
| Class      | A blueprint for creating objects                         | `class Car:`             |
| Object     | An instance created from a class                         | `my_car = Car()`         |
| Attribute  | A variable that belongs to an object or class            | `my_car.color`           |
| Method     | A function defined inside a class                        | `my_car.drive()`         |
| `self`     | Refers to the current object                             | First parameter of methods|
| `__init__` | Constructor, runs automatically when an object is created| Sets up initial attributes|

---

## Part 2: Creating a Class

```python
class Student:
    def __init__(self, name, age):
        self.name = name         # instance attribute
        self.age = age

    def introduce(self):         # instance method
        return f"Hi, I'm {self.name} and I'm {self.age}"

s1 = Student("Ravi", 22)         # create an object
s2 = Student("Anu", 21)
print(s1.introduce())
print(s2.name)
```

Each object has its **own copy** of the instance attributes.

---

## Part 3: Instance vs Class Attributes

```python
class Student:
    school = "ABC College"       # class attribute (shared by all objects)

    def __init__(self, name):
        self.name = name         # instance attribute (unique per object)

s1 = Student("Ravi")
s2 = Student("Anu")
print(s1.school, s2.school)      # both see the same value

Student.school = "XYZ College"   # change it for everyone
print(s1.school)                 # XYZ College
```

| Type               | Defined where        | Shared?                 |
|--------------------|----------------------|-------------------------|
| Instance attribute | Inside `__init__`    | No, one per object      |
| Class attribute    | Directly in the class| Yes, shared by all      |

---

## Part 4: Types of Methods

```python
class Circle:
    pi = 3.14159

    def __init__(self, radius):
        self.radius = radius

    def area(self):                      # instance method: uses self
        return Circle.pi * self.radius ** 2

    @classmethod
    def unit_circle(cls):                # class method: uses cls
        return cls(1)

    @staticmethod
    def is_valid(radius):                # static method: no self or cls
        return radius > 0

c = Circle(5)
print(c.area())
print(Circle.unit_circle().radius)       # 1
print(Circle.is_valid(-2))               # False
```

| Method type | Decorator        | First parameter | Use when                         |
|-------------|------------------|-----------------|----------------------------------|
| Instance    | none             | `self`          | Working with object data         |
| Class       | `@classmethod`   | `cls`           | Alternative constructors, class data|
| Static      | `@staticmethod`  | none            | Utility function related to class|

---

## Part 5: Useful Dunder Methods (Intro)

```python
class Book:
    def __init__(self, title, pages):
        self.title = title
        self.pages = pages

    def __str__(self):                   # for print() and str()
        return f"{self.title} ({self.pages} pages)"

    def __repr__(self):                  # for debugging
        return f"Book('{self.title}', {self.pages})"

b = Book("Python Basics", 300)
print(b)                                 # Python Basics (300 pages)
print(repr(b))                           # Book('Python Basics', 300)
```

---

## Part 6: Encapsulation Basics

```python
class Account:
    def __init__(self, balance):
        self._balance = balance          # single _ = "protected" by convention
        self.__pin = 1234                # double __ = name mangled (private-ish)

    def deposit(self, amount):
        if amount > 0:
            self._balance += amount

    def get_balance(self):
        return self._balance
```

- `_name` is a convention meaning "internal use, please don't touch"
- `__name` is name mangled to `_ClassName__name`, which makes accidental access harder
- Python does not truly block access; it relies on convention

### Property (getter and setter the Pythonic way)
```python
class Person:
    def __init__(self, age):
        self._age = age

    @property
    def age(self):                       # access like an attribute
        return self._age

    @age.setter
    def age(self, value):
        if value < 0:
            raise ValueError("Age cannot be negative")
        self._age = value

p = Person(20)
p.age = 25                               # calls the setter
print(p.age)
```

---

## Handy Tips
- Class names use `PascalCase`, methods and variables use `snake_case`
- `self` is just a convention, but always use it
- Every instance method must have `self` as its first parameter
- `type(obj)` shows the class, `isinstance(obj, Class)` checks it
- `obj.__dict__` shows an object's attributes
- Use `__str__` for users and `__repr__` for developers

## Common Mistakes
- Forgetting `self` in the method definition (raises `TypeError`)
- Forgetting `self.` when setting attributes (`name = name` does nothing)
- Using a mutable class attribute like a list, which is shared by all objects
- Calling an instance method on the class without an object
- Expecting `__name` attributes to be fully private
