
# Python Notes – Functions, Scope & Comprehensions

## 1. Functions
- Used to group reusable blocks of code.
- `def` – Keyword used to define a function.
- Parameters – Values passed into a function.
- `return` – Sends a result back to the caller.
- Default arguments – Provide a default value if no argument is passed.
- Avoids code repetition and improves readability.

Example:
```python
def add(a, b):
    return a + b

print(add(10, 20))
```

## 2. Scope
- Scope defines where a variable can be accessed.
- Local variable – Declared inside a function.
- Global variable – Declared outside a function.
- `global` – Allows modification of a global variable inside a function.
- Variables inside a function are generally not accessible outside it.

Example:
```python
x = 10  # Global variable

def display():
    y = 20  # Local variable
    print(x, y)

display()
```

## 3. Comprehensions
- Used to create new collections in a shorter way.
- List comprehension – Creates a list.
- Dictionary comprehension – Creates a dictionary.
- Set comprehension – Creates a set.
- Can include conditions using `if`.

Example:
```python
squares = [x*x for x in range(1, 6)]
print(squares)
```

Output:
```text
[1, 4, 9, 16, 25]
```
