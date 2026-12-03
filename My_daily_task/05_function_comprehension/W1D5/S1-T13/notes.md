# Functions, Scope & Comprehensions 

## 1. Functions

### What is a Function?
A function is a reusable block of code that performs a specific task. It helps avoid code repetition and makes programs easier to read and maintain.

### Why Use Functions?
- Reuse code multiple times
- Improve readability
- Break complex problems into smaller parts
- Simplify testing and debugging

### Basic Syntax
```python
def greet(name):
    return f"Hello, {name}"

print(greet("Vethavarshini"))
```

### Key Concepts
- `def` keyword is used to define a function.
- Parameters are inputs passed to a function.
- `return` sends a value back to the caller.
- Functions can have zero, one, or many parameters.

---

## 2. Scope

### What is Scope?
Scope determines where a variable can be accessed in a program.

### Types of Scope

#### Local Scope
Variables created inside a function.

```python
def test():
    x = 10
    print(x)
```

`x` exists only inside the function.

#### Global Scope
Variables created outside functions.

```python
count = 100

def show():
    print(count)
```

`count` can be accessed throughout the program.

### Why Scope Matters?
- Prevents variable conflicts
- Improves code organization
- Protects data from unwanted changes

---

## 3. Comprehensions

### What are Comprehensions?
A concise way to create collections such as lists, sets, and dictionaries.

### List Comprehension

Traditional Loop:

```python
squares = []

for x in range(5):
    squares.append(x * x)
```

Using List Comprehension:

```python
squares = [x * x for x in range(5)]
```

### Dictionary Comprehension

```python
squares = {x: x * x for x in range(5)}
```

### Set Comprehension

```python
evens = {x for x in range(10) if x % 2 == 0}
```

### Benefits
- Shorter code
- Better readability
- Faster collection creation

### When to Use
Use comprehensions for simple transformations and filtering. Avoid complex logic that reduces readability.

---
