# Personal Notes: Inheritance & Method Overriding

## 1. Inheritance

Inheritance allows a child class to acquire the properties and methods of a parent class.

It helps us reuse existing code instead of writing the same code again.

### Example

class Animal:
    def speak(self):
        print("Some sound")


class Dog(Animal):
    pass


dog = Dog()
dog.speak()

**Output:**
Some sound

### Key Points
- `Animal` is the parent class.
- `Dog` is the child class.
- `Dog` inherits the `speak()` method from `Animal`.
- The child class can also have its own methods and attributes.
- Inheritance represents an "is-a" relationship.

---

## 2. Method Overriding

Method overriding occurs when a child class defines a method with the same name as a method in its parent class.

The child class provides its own implementation of that method.

### Example

class Animal:
    def speak(self):
        print("Some sound")


class Dog(Animal):
    def speak(self):
        print("Woof!")


animal = Animal()
dog = Dog()

animal.speak()
dog.speak()

**Output:**
Some sound
Woof!

### Key Points
- The child class uses the same method name as the parent.
- The child class provides different behaviour.
- The overridden method is called when using the child object.
- Method overriding supports runtime polymorphism.

---

## 3. Using super()

`super()` allows a child class to call methods from its parent class.

It is useful when we want to extend the parent's functionality instead of completely replacing it.

### Example

class Animal:
    def describe(self):
        print("I am an animal")


class Dog(Animal):
    def describe(self):
        super().describe()
        print("I am a dog")


dog = Dog()
dog.describe()

**Output:**
I am an animal
I am a dog

### Key Points
- `super()` calls the next implementation in the method resolution order.
- It is commonly used to access parent class methods.
- It is useful when overriding methods or constructors.

---

## 4. Difference Between Inheritance and Method Overriding

| Inheritance | Method Overriding |
|---|---|
| Allows a child class to reuse parent class functionality. | Allows a child class to change inherited method behaviour. |
| Establishes a parent-child relationship. | Customises an inherited method. |
| Reduces code duplication. | Provides specialised behaviour. |

---

## 5. Advantages of Inheritance

1. Code reusability.
2. Reduces code duplication.
3. Makes code easier to maintain.
4. Supports method overriding.
5. Helps implement polymorphism.

---

## 6. Common Mistakes

- Forgetting `self` in instance methods.
- Using inheritance without a proper parent-child relationship.
- Forgetting `super().__init__()` when parent initialization is required.
- Incorrectly changing method parameters when overriding.
- Assuming overriding deletes the parent method.

---

## 7. Quick Revision Questions

1. What is inheritance?
2. What is a parent class?
3. What is a child class?
4. What is method overriding?
5. What is the purpose of `super()`?
6. What is runtime polymorphism?
7. What are the advantages of inheritance?

---

## 8. Practical Learning Checklist

Before starting hands-on practice, I should be able to:

- [ ] Create a parent class.
- [ ] Create a child class.
- [ ] Inherit methods from a parent class.
- [ ] Override a parent class method.
- [ ] Use `super()` to call parent functionality.
- [ ] Explain the difference between inheritance and method overriding.

---

## 9. One-Line Summary

**Inheritance** allows a child class to reuse and extend parent class functionality.

**Method Overriding** allows a child class to provide its own implementation of an inherited method.

**super()** allows a child class to call the next implementation in the method resolution order.