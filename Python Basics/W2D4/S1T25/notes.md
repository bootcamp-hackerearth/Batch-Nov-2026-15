# Python – Classes & Objects (OOP Introduction)

## 1. What is OOP?
- OOP = Object-Oriented Programming.
- A programming approach that organizes code using **classes and objects**.
- Helps make code reusable, organized and easier to maintain.

## 2. Class
- A class is a **blueprint** used to create objects.
- Defines the properties (attributes) and behaviours (methods) of objects.

```python
class Car:
    brand = "Toyota"

    def drive(self):
        print("Car is moving")
```

## 3. Object
- An object is an **instance of a class**.
- Each object can have its own data.

```python
car1 = Car()
car2 = Car()

car1.drive()
```

## 4. Constructor – `__init__()`
- Special method called automatically when an object is created.
- Used to initialize object attributes.

```python
class Student:
    def __init__(self, name, age):
        self.name = name
        self.age = age

s1 = Student("Amith", 21)
```

## 5. `self` Keyword
- Refers to the current object.
- Used to access that object's attributes and methods.
- Must be the first parameter of normal instance methods.

```python
class Student:
    def __init__(self, name):
        self.name = name

    def display(self):
        print(self.name)
```

## 6. Attributes & Methods
- **Attributes:** Variables that store object data.
- **Methods:** Functions defined inside a class that describe its behaviour.

```python
class Phone:
    def __init__(self, brand):
        self.brand = brand  # Attribute

    def call(self):        # Method
        print("Calling...")
```

## 7. Instance vs Class Variables

| Class variable | Instance variable |
|---|---|
| Shared by all objects | Belongs to each object |
| Defined inside class | Usually defined using `self` |
| Common value | Can have different values |

```python
class Employee:
    company = "ABC"  # Class variable

    def __init__(self, name):
        self.name = name  # Instance variable
```

## 8. Four Pillars of OOP

1. **Encapsulation:** Bundling data and methods inside a class.
2. **Inheritance:** One class can reuse another class's functionality.
3. **Polymorphism:** Same method/interface can behave differently for different objects.
4. **Abstraction:** Hiding implementation details and exposing essential functionality.

## 9. Why OOP?
- Code reusability.
- Better organization.
- Easier maintenance.
- Represents real-world entities naturally.

## Quick Revision

- Class = Blueprint
- Object = Instance of a class
- `__init__()` = Initializes an object
- `self` = Current object
- Attribute = Data
- Method = Behaviour
- Inheritance = Reusing another class
- Encapsulation = Bundling data and methods
- Polymorphism = Different behaviours through a common interface
- Abstraction = Hiding implementation details

**Project connection – Production Tracer:**

- `Lot` → Class representing a production lot.
- `lot1`, `lot2` → Objects representing individual lots.
- `lot_number`, `quantity`, `status` → Attributes.
- `update_status()` → Method to change lot status.