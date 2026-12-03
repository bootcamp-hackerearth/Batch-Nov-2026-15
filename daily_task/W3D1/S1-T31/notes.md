# S1-T31 – Inheritance & Method Overriding
## W3D1 – Foundation / Learning Task

## 1. Introduction to Inheritance

Inheritance is an important concept in Object-Oriented Programming (OOP). It allows one class to acquire the attributes and methods of another class.

The class providing the features is called the **parent class** or **base class**. The class receiving those features is called the **child class** or **derived class**.

### Why is inheritance used?

- Code reusability: avoid writing the same code repeatedly.
- Maintainability: common functionality can be managed in one place.
- Extensibility: child classes can add their own attributes and methods.
- Organization: related classes can be arranged in a logical hierarchy.

### Example

A manufacturing company may have different employee types:

- Employee
- Manager
- Engineer
- Intern

All employees have common information such as name, employee ID and salary. Instead of defining these attributes separately in every class, we can create an `Employee` parent class and allow the other classes to inherit from it.

## 2. Basic Inheritance Syntax

```python
class Parent:
    def display(self):
        print("Parent class")


class Child(Parent):
    pass


obj = Child()
obj.display()
```

Output:

```text
Parent class
```

The syntax `class Child(Parent)` indicates that `Child` inherits from `Parent`.

The child class can access the parent's methods and attributes.

### Important terminology

| Term | Meaning |
|---|---|
| Parent class | Class whose features are inherited |
| Child class | Class that inherits from another class |
| Base class | Another name for parent class |
| Derived class | Another name for child class |
| Code reusability | Reusing existing code instead of rewriting it |

## 3. Types of Inheritance in Python

Python supports different inheritance structures.

### 3.1 Single Inheritance

One child class inherits from one parent class.

```python
class Employee:
    def work(self):
        print("Employee is working")


class Manager(Employee):
    pass
```

### 3.2 Multilevel Inheritance

A class inherits from a child class, forming multiple levels.

```python
class Employee:
    pass


class Engineer(Employee):
    pass


class SeniorEngineer(Engineer):
    pass
```

### 3.3 Hierarchical Inheritance

Multiple child classes inherit from the same parent class.

```python
class Employee:
    def work(self):
        print("Working")


class Engineer(Employee):
    pass


class Manager(Employee):
    pass
```

### 3.4 Multiple Inheritance

One child class inherits from multiple parent classes.

```python
class Employee:
    def work(self):
        print("Working")


class TechnicalSkill:
    def debug(self):
        print("Debugging software")


class Engineer(Employee, TechnicalSkill):
    pass
```

The `Engineer` class inherits functionality from both `Employee` and `TechnicalSkill`.

## 4. The super() Function

The `super()` function allows a child class to access methods defined in its parent class.

It is commonly used to call the parent constructor.

### Example

```python
class Employee:
    def __init__(self, name, employee_id):
        self.name = name
        self.employee_id = employee_id


class Manager(Employee):
    def __init__(self, name, employee_id, department):
        super().__init__(name, employee_id)
        self.department = department


manager = Manager("Arun", 101, "Production")

print(manager.name)
print(manager.employee_id)
print(manager.department)
```

Output:

```text
Arun
101
Production
```

### Understanding super().__init__()

The parent class initializes:

- Employee name
- Employee ID

The child class initializes:

- Department

The statement `super().__init__(name, employee_id)` calls the parent constructor instead of repeating the initialization code.

### Advantages of super()

- Avoids duplicate initialization code.
- Reuses parent class functionality.
- Makes inheritance easier to maintain.
- Supports cooperative multiple inheritance through Python's MRO.

## 5. Method Overriding

Method overriding occurs when a child class provides its own implementation of a method already defined in the parent class.

The method name remains the same, but its behaviour changes.

### Example

```python
class Employee:
    def calculate_salary(self):
        return 30000


class Engineer(Employee):
    def calculate_salary(self):
        return 50000


class Intern(Employee):
    def calculate_salary(self):
        return 15000


employee = Employee()
engineer = Engineer()
intern = Intern()

print(employee.calculate_salary())
print(engineer.calculate_salary())
print(intern.calculate_salary())
```

Output:

```text
30000
50000
15000
```

All three classes use the method `calculate_salary()`, but each class provides a different implementation.

### Why is method overriding useful?

Different categories may require different business rules.

For example:

- Employee: fixed monthly salary.
- Engineer: base salary plus technical allowance.
- Intern: stipend based on working days.

Instead of creating unrelated methods, we can override the same method in each child class.

## 6. Polymorphism

Polymorphism means "one interface, multiple behaviours."

It allows different objects to respond differently to the same method call.

### Example

```python
class Employee:
    def calculate_salary(self):
        return 30000


class Engineer(Employee):
    def calculate_salary(self):
        return 50000


class Intern(Employee):
    def calculate_salary(self):
        return 15000


employees = [
    Employee(),
    Engineer(),
    Intern()
]

for employee in employees:
    print(employee.calculate_salary())
```

Output:

```text
30000
50000
15000
```

Python automatically calls the appropriate method depending on the actual object's class.

### Difference between inheritance and polymorphism

- Inheritance allows a child class to reuse parent functionality.
- Polymorphism allows different classes to provide different behaviours through a common interface.

Method overriding is one way to achieve runtime polymorphism.

## 7. Multiple Inheritance

Multiple inheritance allows a class to inherit from more than one parent class.

### Example

```python
class Employee:
    def work(self):
        print("Employee is working")


class TechnicalSkill:
    def debug(self):
        print("Debugging software")


class Engineer(Employee, TechnicalSkill):
    pass


engineer = Engineer()

engineer.work()
engineer.debug()
```

Output:

```text
Employee is working
Debugging software
```

The `Engineer` class can access methods from both parent classes.

### Advantages

- Reuse functionality from multiple classes.
- Combine different capabilities.
- Reduce repeated code.

### Disadvantages

- Can make class relationships complicated.
- May create ambiguity when multiple parents define the same method.
- Requires understanding Method Resolution Order.

## 8. Mixins

A mixin is a small class that provides additional reusable functionality to another class through inheritance.

A mixin usually represents a specific capability rather than a complete standalone entity.

### Example

```python
class ReportMixin:
    def generate_report(self):
        print("Generating employee report")


class Employee:
    def __init__(self, name):
        self.name = name


class Consultant(Employee, ReportMixin):
    pass


consultant = Consultant("Rahul")
consultant.generate_report()
```

Output:

```text
Generating employee report
```

Here:

- `Employee` provides the employee information.
- `ReportMixin` provides report generation.
- `Consultant` combines both functionalities.

### Where are mixins useful?

- Logging
- Reporting
- Serialization
- Validation
- Auditing

## 9. Method Resolution Order (MRO)

When a class inherits from multiple parent classes, Python needs to determine which class should be searched first when looking for a method.

This search order is called Method Resolution Order (MRO).

Python uses the C3 linearization algorithm to calculate the MRO.

### Example

```python
class Employee:
    pass


class Engineer(Employee):
    pass


class ReportMixin:
    pass


class Consultant(Engineer, ReportMixin):
    pass


print(Consultant.__mro__)
```

The `__mro__` attribute displays the order in which Python searches the class hierarchy.

You can also use:

```python
help(Consultant)
```

### Why is MRO important?

- Determines which method implementation gets executed.
- Helps resolve ambiguity in multiple inheritance.
- Makes method lookup predictable.

## 10. Practical Application in MFG-CP-03

MFG-CP-03 is a Production Traceability and Lot Genealogy system.

Inheritance could be used to share common functionality between related traceability records.

### Example

```python
class TraceabilityRecord:
    def __init__(self, record_id, created_at):
        self.record_id = record_id
        self.created_at = created_at


class LotRecord(TraceabilityRecord):
    def __init__(self, record_id, created_at, lot_number):
        super().__init__(record_id, created_at)
        self.lot_number = lot_number


class SerialRecord(TraceabilityRecord):
    def __init__(self, record_id, created_at, serial_number):
        super().__init__(record_id, created_at)
        self.serial_number = serial_number
```

Both `LotRecord` and `SerialRecord` inherit common record information.

### Potential project applications

1. Share common validation behaviour between related domain models.
2. Reuse common audit or timestamp functionality.
3. Override methods when different record types require different behaviour.
4. Use mixins for optional capabilities such as logging or reporting.
5. Use polymorphism when processing different record types through a common interface.

**Important:** Inheritance should only be introduced when there is a genuine shared relationship or behaviour. Existing MFG-CP-03 dataclasses should not be refactored unnecessarily.

## 11. Important Differences

| Concept | Purpose |
|---|---|
| Inheritance | Reuses parent class features |
| super() | Accesses parent class functionality |
| Method overriding | Changes inherited method behaviour |
| Polymorphism | Same method call, different behaviour |
| Multiple inheritance | Inherits from multiple parent classes |
| Mixin | Adds a focused reusable capability |
| MRO | Determines method lookup order |

## 12. Common Mistakes

1. Forgetting `super().__init__()` when the parent constructor must initialize inherited attributes.
2. Using a different method name instead of overriding the intended method.
3. Repeating parent initialization logic unnecessarily.
4. Creating overly complicated multiple inheritance hierarchies.
5. Assuming every child class must override every parent method.
6. Ignoring MRO when multiple parents contain methods with the same name.
7. Confusing method overriding with method overloading.

## 13. Key Terms for Revision

- Inheritance
- Parent class
- Child class
- Base class
- Derived class
- `super()`
- Constructor
- Method overriding
- Polymorphism
- Multiple inheritance
- Mixin
- Method Resolution Order (MRO)
- C3 linearization

## 14. Five Points to Explain to the Trainer

1. Inheritance allows a child class to reuse attributes and methods from a parent class.
2. `super()` is used to call parent class functionality, especially its constructor.
3. Method overriding allows child classes to provide specialized implementations of inherited methods.
4. Polymorphism allows different objects to respond differently to the same method call.
5. Multiple inheritance, mixins and MRO help combine functionality while controlling method lookup.

## 15. Conclusion

Inheritance and method overriding are important OOP concepts that improve code reusability, organization and flexibility.

Inheritance provides shared functionality, overriding supports specialized behaviour, and polymorphism allows different objects to be handled through a common interface.

These concepts will be applied in the guided hands-on exercises and future MFG-CP-03 implementation tasks.