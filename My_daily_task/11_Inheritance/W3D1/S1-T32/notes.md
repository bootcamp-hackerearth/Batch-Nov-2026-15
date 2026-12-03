# Inheritance & Polymorphism

### Inheritance
Allows a child class to reuse attributes and methods from a parent class.

Example:
```python
class Manager(Employee):
    pass
```

### super()
Used to call the parent class constructor.

```python
super().__init__(name, salary)
```

### Method Overriding
Child classes can provide their own implementation of a parent method.

```python
def calculate_salary(self):
    return self.salary + 5000
```

### Multiple Inheritance
A class can inherit from multiple parent classes.

```python
class Consultant(Engineer, ReportMixin):
    pass
```

### Mixin
A lightweight class used to add extra functionality.

### Polymorphism
The same function can work with different object types.

```python
def payroll(emp):
    print(emp.calculate_salary())
```

![alt text](image.png)