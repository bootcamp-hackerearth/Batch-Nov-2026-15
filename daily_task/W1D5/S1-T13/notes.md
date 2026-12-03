# S1-T12 – Functions, Scope & Comprehensions

**Project:** MFG-CP-03 – Production Traceability & Lot Genealogy  
**Sprint:** 1  
**Day:** W1D5  
**Task ID:** S1-T12  
**Topic:** Functions, Scope & Comprehensions  
**Date:** 20-11-2026  
**Task Type:** Concept Clarity / Foundation

---

## 1. Introduction

Functions, Scope and Comprehensions are important Python concepts used to write clean, reusable and organized programs.

In a manufacturing application like MFG-CP-03, we need to perform operations such as validating lot details, calculating production quantities, filtering records and generating traceability information.

Instead of writing the same logic repeatedly, we can organize it into functions. Scope determines where variables can be accessed, while comprehensions provide a concise way to create lists, dictionaries and sets from existing collections.

The three main topics covered are:

1. Functions – Reusable blocks of code that perform specific operations.
2. Scope – Determines where a variable can be accessed.
3. Comprehensions – A shorter way to create collections using existing data.

---

# 2. Functions in Python

## 2.1 What is a Function?

A function is a reusable block of code designed to perform a particular task.

Instead of writing the same code multiple times, we can write it once inside a function and call it whenever required.

### Example

```python
def greet():
    print("Welcome to MFG-CP-03")


greet()
greet()
```

**Output:**

```text
Welcome to MFG-CP-03
Welcome to MFG-CP-03
```

Here:

- `def` is the keyword used to define a function.
- `greet` is the function name.
- Parentheses `()` are used to define the function parameters.
- The indented statement is the function body.
- `greet()` calls and executes the function.

## 2.2 Why are Functions Used?

Functions are useful because they:

1. Reduce repeated code.
2. Make programs easier to understand.
3. Divide large programs into smaller tasks.
4. Make testing and debugging easier.
5. Allow the same logic to be reused in different parts of an application.

For example, in MFG-CP-03, we may need to validate a lot number in multiple places. Instead of writing the validation logic repeatedly, we can create one function and reuse it.

## 2.3 Function Parameters and Arguments

Parameters are variables defined inside a function declaration. Arguments are the actual values passed when calling that function.

### Example

```python
def calculate_total(quantity, price):
    total = quantity * price
    print(total)


calculate_total(5, 100)
```

**Output:**

```text
500
```

In this example:

- `quantity` and `price` are parameters.
- `5` and `100` are arguments.
- The function multiplies them and displays the result.

## 2.4 Return Statement

The `return` statement sends a result back to the part of the program that called the function.

### Example

```python
def calculate_total(quantity, price):
    total = quantity * price
    return total


result = calculate_total(5, 100)

print(result)
```

**Output:**

```text
500
```

The difference between `print()` and `return()`:

- `print()` displays information on the screen.
- `return` sends a value back so it can be stored, reused or processed further.

**Important:** A function without an explicit return statement returns `None` by default.

## 2.5 Default Parameters

A default parameter is a parameter that already has a value assigned in the function definition.

If the caller does not provide an argument for that parameter, Python uses the default value.

### Example

```python
def calculate_price(quantity, price, tax=0):
    total = quantity * price
    return total + (total * tax / 100)


print(calculate_price(2, 500))
print(calculate_price(2, 500, 10))
```

**Output:**

```text
1000.0
1100.0
```

In the first call, the default tax value of 0 is used.

In the second call, the supplied tax value of 10 is used.

## 2.6 Keyword Arguments

Keyword arguments allow us to pass values by specifying parameter names.

### Example

```python
def create_lot(lot_number, quantity, unit):
    print(lot_number, quantity, unit)


create_lot(
    lot_number="LOT-001",
    quantity=500,
    unit="pcs"
)
```

This makes function calls easier to understand, especially when a function has several parameters.

## 2.7 Types of Arguments

Python supports different ways of passing arguments.

| Type | Explanation |
|---|---|
| Positional arguments | Values are assigned based on their position. |
| Keyword arguments | Values are assigned using parameter names. |
| Default arguments | Parameters use predefined values when no argument is supplied. |
| Variable-length positional arguments (`*args`) | Allow a function to accept multiple positional arguments. |
| Variable-length keyword arguments (`**kwargs`) | Allow a function to accept multiple keyword arguments. |

### Example using `*args`

```python
def calculate_sum(*numbers):
    return sum(numbers)


print(calculate_sum(10, 20, 30))
```

**Output:**

```text
60
```

`*args` collects multiple positional arguments into a tuple.

### Example using `**kwargs`

```python
def display_details(**details):
    for key, value in details.items():
        print(f"{key}: {value}")


display_details(
    lot_number="LOT-001",
    quantity=500,
    unit="pcs"
)
```

`**kwargs` collects keyword arguments into a dictionary.

## 2.8 Lambda Functions

A lambda function is a small anonymous function that can contain a single expression.

It is useful when a short function is required for a simple operation.

### Example

```python
calculate_total = lambda quantity, price: quantity * price

print(calculate_total(5, 100))
```

**Output:**

```text
500
```

Lambda functions are commonly used with functions such as `map()`, `filter()` and `sorted()`.

For larger or more complex operations, normal functions defined using `def` are generally easier to read and maintain.

---

# 3. Scope in Python

## 3.1 What is Scope?

Scope determines where a variable can be accessed or used in a Python program.

A variable created inside a function is generally available only within that function, while a variable defined outside functions can be accessed from different parts of the module.

Understanding scope helps prevent unexpected changes to variables.

## 3.2 Local Variables

A local variable is created inside a function and can normally be accessed only within that function.

### Example

```python
def calculate_quantity():
    quantity = 500
    print(quantity)


calculate_quantity()
```

**Output:**

```text
500
```

Here, `quantity` is a local variable.

Trying to access it outside the function will result in a `NameError`:

```python
print(quantity)
```

This happens because the variable is not defined in the current scope.

## 3.3 Global Variables

A global variable is defined at the module level, outside functions.

It can be read from inside functions unless a local variable with the same name changes which variable is referenced.

### Example

```python
production_status = "ACTIVE"


def display_status():
    print(production_status)


display_status()
```

**Output:**

```text
ACTIVE
```

Here, `production_status` is a global variable because it is defined outside the function.

### Modifying Global Variables

The `global` keyword allows a function to assign to a global variable.

```python
production_status = "ACTIVE"


def update_status():
    global production_status
    production_status = "COMPLETED"


update_status()

print(production_status)
```

**Output:**

```text
COMPLETED
```

Although `global` is available, it should be used carefully because modifying global variables from many functions can make programs difficult to maintain.

Passing values through function parameters and returning updated results is usually a cleaner approach.

## 3.4 Enclosing Scope

Enclosing scope occurs when a function is defined inside another function.

The inner function can access variables belonging to the outer function.

### Example

```python
def production_details():

    order_number = "PO-101"

    def display_order():
        print(order_number)

    display_order()


production_details()
```

**Output:**

```text
PO-101
```

Here:

- `production_details()` is the outer function.
- `display_order()` is the inner function.
- `order_number` belongs to the enclosing scope of `display_order()`.

## 3.5 The `nonlocal` Keyword

The `nonlocal` keyword allows an inner function to modify a variable belonging to its nearest enclosing function scope.

### Example

```python
def production_counter():

    count = 0

    def increase_count():
        nonlocal count
        count += 1

    increase_count()
    increase_count()

    print(count)


production_counter()
```

**Output:**

```text
2
```

Without `nonlocal`, assigning to `count` inside the inner function would create a local variable instead of modifying the enclosing variable.

## 3.6 LEGB Rule

Python follows the LEGB rule when searching for a variable name.

LEGB stands for:

| Order | Scope | Meaning |
|---|---|---|
| L | Local | Variables inside the current function. |
| E | Enclosing | Variables in outer functions. |
| G | Global | Variables defined at module level. |
| B | Built-in | Names provided by Python, such as `len()` and `print()`. |

Python searches for a variable in this order until it finds a matching name.

### Example

```python
status = "GLOBAL"


def outer_function():
    status = "ENCLOSING"

    def inner_function():
        status = "LOCAL"
        print(status)

    inner_function()


outer_function()
```

**Output:**

```text
LOCAL
```

The local variable is selected first because local scope has the highest priority.

---

# 4. Comprehensions in Python

## 4.1 What is a Comprehension?

A comprehension is a concise way to create a new collection from an existing iterable.

An iterable is something that can be processed one element at a time, such as a list, tuple, string or range.

Comprehensions help reduce lengthy loops when creating lists, dictionaries or sets.

Python supports:

1. List comprehensions.
2. Dictionary comprehensions.
3. Set comprehensions.
4. Generator expressions.

## 4.2 List Comprehension

A list comprehension creates a new list using a single expression.

### Normal For Loop

```python
numbers = [1, 2, 3, 4, 5]

squares = []

for number in numbers:
    squares.append(number ** 2)

print(squares)
```

**Output:**

```text
[1, 4, 9, 16, 25]
```

### Using List Comprehension

```python
numbers = [1, 2, 3, 4, 5]

squares = [number ** 2 for number in numbers]

print(squares)
```

**Output:**

```text
[1, 4, 9, 16, 25]
```

Both approaches produce the same result, but the comprehension is shorter.

### List Comprehension with a Condition

We can add an `if` condition to filter elements.

```python
numbers = [1, 2, 3, 4, 5, 6, 7, 8]

even_numbers = [
    number for number in numbers
    if number % 2 == 0
]

print(even_numbers)
```

**Output:**

```text
[2, 4, 6, 8]
```

Only even numbers are included in the new list.

## 4.3 Dictionary Comprehension

A dictionary comprehension creates a new dictionary using key-value pairs.

### Example

```python
items = ["Keyboard", "Mouse", "Monitor"]

item_ids = {
    item: index
    for index, item in enumerate(items, start=1)
}

print(item_ids)
```

**Output:**

```text
{
    'Keyboard': 1,
    'Mouse': 2,
    'Monitor': 3
}
```

Here:

- `enumerate()` provides both an index and an item.
- Each item becomes a dictionary key.
- Its index becomes the corresponding value.

## 4.4 Set Comprehension

A set comprehension creates a set from an iterable.

A set stores unique values and automatically removes duplicates.

### Example

```python
statuses = ["ACTIVE", "HOLD", "ACTIVE", "COMPLETED"]

unique_statuses = {
    status for status in statuses
}

print(unique_statuses)
```

**Possible output:**

```text
{'ACTIVE', 'HOLD', 'COMPLETED'}
```

The order of elements in a set is not guaranteed.

## 4.5 Generator Expressions

A generator expression produces values one at a time instead of creating the entire collection immediately.

This can be useful when processing large amounts of data.

### Example

```python
numbers = (number ** 2 for number in range(1, 6))

for number in numbers:
    print(number)
```

**Output:**

```text
1
4
9
16
25
```

Unlike a list comprehension, a generator expression does not store all generated values in a list at once.

## 4.6 Nested Comprehensions

A nested comprehension can be used when processing nested collections.

### Example

```python
matrix = [
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 9]
]

numbers = [
    value
    for row in matrix
    for value in row
]

print(numbers)
```

**Output:**

```text
[1, 2, 3, 4, 5, 6, 7, 8, 9]
```

The nested comprehension processes each row and then each value inside that row.

However, deeply nested comprehensions can be difficult to read. In such cases, normal loops are preferable.

---

# 5. Important Built-in Functions Used with Comprehensions

Python provides several built-in functions that are useful when processing collections.

| Function | Purpose | Example |
|---|---|---|
| `len()` | Returns the number of elements. | `len(lots)` |
| `sum()` | Calculates the sum of numeric values. | `sum(quantities)` |
| `min()` | Returns the smallest value. | `min(quantities)` |
| `max()` | Returns the largest value. | `max(quantities)` |
| `sorted()` | Returns a sorted list. | `sorted(lot_numbers)` |
| `enumerate()` | Provides an index and value. | `enumerate(lots)` |
| `zip()` | Combines elements from multiple iterables. | `zip(items, quantities)` |
| `any()` | Returns True if at least one element is true. | `any(quantities)` |
| `all()` | Returns True if every element is true. | `all(quantities)` |

These functions are especially useful when processing manufacturing records and production data.

---

# 6. Practical Application in MFG-CP-03

Functions, scope and comprehensions can be used in several areas of the production traceability system.

## 6.1 Functions for Lot Validation

The `Lot` model contains fields such as `lot_number`, `quantity`, `unit` and `status`.

We can create a function to check whether a lot has valid basic information.

### Example

```python
def validate_lot(lot):

    if not lot.lot_number:
        return False

    if lot.quantity <= 0:
        return False

    if not lot.unit:
        return False

    return True
```

This function accepts a Lot object and checks three basic conditions.

It returns `True` if the conditions pass and `False` otherwise.

This is an example of how reusable validation logic can be separated from the data model.

## 6.2 Functions for Production Quantity Calculation

The `ProductionOrder` model stores planned production quantity and actual good quantity.

A function can calculate the difference between the planned and good quantities.

```python
def calculate_remaining_quantity(order):

    remaining = order.qty_planned - order.qty_good

    return remaining
```

For example:

- Planned quantity: 100
- Good quantity: 80
- Remaining quantity: 20

This helps monitor production progress.

## 6.3 Scope in Project Configuration

The project already contains a centralized `config.py` file.

Configuration values such as:

- `SERIAL_PREFIX_LENGTH`
- `RECALL_MAX_DEPTH`
- `TRACE_TIMEOUT_SECONDS`

can be imported into other modules when required.

Keeping configuration separate avoids repeatedly defining the same values in different files.

For example:

```python
from config import SERIAL_PREFIX_LENGTH

def validate_serial(serial_number):
    return len(serial_number) >= SERIAL_PREFIX_LENGTH
```

Here, `serial_number` is a local function parameter, while `SERIAL_PREFIX_LENGTH` is imported from the configuration module.

## 6.4 List Comprehensions for Filtering Lots

Imagine we have several lot records and want to identify lots that are currently on hold.

```python
lots = [
    {"lot_number": "LOT-001", "status": "RECEIVED"},
    {"lot_number": "LOT-002", "status": "HOLD"},
    {"lot_number": "LOT-003", "status": "HOLD"},
    {"lot_number": "LOT-004", "status": "COMPLETED"}
]

held_lots = [
    lot for lot in lots
    if lot["status"] == "HOLD"
]

print(held_lots)
```

**Output:**

```text
[
    {'lot_number': 'LOT-002', 'status': 'HOLD'},
    {'lot_number': 'LOT-003', 'status': 'HOLD'}
]
```

This can be useful when generating reports about held or blocked manufacturing lots.

## 6.5 Dictionary Comprehensions for Lot Information

A dictionary comprehension can help create a lookup structure using lot numbers.

```python
lots = [
    {"lot_number": "LOT-001", "quantity": 500},
    {"lot_number": "LOT-002", "quantity": 300},
    {"lot_number": "LOT-003", "quantity": 700}
]

lot_quantities = {
    lot["lot_number"]: lot["quantity"]
    for lot in lots
}

print(lot_quantities)
```

**Output:**

```text
{
    'LOT-001': 500,
    'LOT-002': 300,
    'LOT-003': 700
}
```

This creates a dictionary where the lot number is the key and the quantity is the value.

These examples demonstrate possible uses of the concepts. They are not additional features already implemented in the project.

---

# 7. Best Practices

1. Give functions meaningful names that describe their purpose.
2. Keep functions focused on one main responsibility.
3. Use parameters and return values instead of depending unnecessarily on global variables.
4. Avoid modifying global variables unless there is a clear reason.
5. Use comprehensions for simple collection transformations and filtering.
6. Prefer normal loops when comprehension logic becomes complicated.
7. Use meaningful variable names.
8. Add docstrings to explain the purpose of important functions.
9. Test functions independently using different inputs.
10. Avoid unnecessarily long functions and deeply nested logic.

---

# 8. Common Mistakes to Avoid

| Mistake | Explanation |
|---|---|
| Forgetting to call a function | Defining a function does not automatically execute it. |
| Forgetting `return` | A function may return `None` when a result was expected. |
| Accessing a local variable outside its function | Local variables are limited to their scope. |
| Modifying global variables unnecessarily | Can make program behaviour difficult to track. |
| Incorrect comprehension syntax | The expression and `for` clause must be in the correct order. |
| Creating overly complicated comprehensions | Makes code harder to understand and maintain. |
| Confusing `*args` and `**kwargs` | `*args` collects positional arguments; `**kwargs` collects keyword arguments. |

---

# 9. Key Terms for Revision

| Term | Meaning |
|---|---|
| Function | Reusable block of code. |
| `def` | Keyword used to define a function. |
| Parameter | Variable declared in a function definition. |
| Argument | Value passed to a function. |
| `return` | Sends a result back from a function. |
| Lambda | Small anonymous function. |
| Scope | Determines where a variable can be accessed. |
| Local variable | Variable defined inside a function. |
| Global variable | Variable defined at module level. |
| Enclosing scope | Scope of an outer function. |
| LEGB | Local, Enclosing, Global and Built-in lookup order. |
| `global` | Allows assignment to a global variable. |
| `nonlocal` | Allows assignment to an enclosing function variable. |
| List comprehension | Concise way to create lists. |
| Dictionary comprehension | Concise way to create dictionaries. |
| Set comprehension | Concise way to create sets. |
| Generator expression | Produces values one at a time. |

---

# 10. Quick Revision – Explain in Your Own Words

1. What is a function, and why do we use it?
2. What is the difference between a parameter and an argument?
3. What is the difference between `print()` and `return`?
4. What is the difference between local and global variables?
5. Explain the LEGB rule.
6. What is the purpose of `global` and `nonlocal`?
7. What is a list comprehension?
8. What is the difference between a list comprehension and a generator expression?
9. How can comprehensions help filter manufacturing lot records?
10. Why should complex comprehensions be avoided?

---

# 11. Learning Outcome

After completing this topic, I should be able to:

- Define and call reusable Python functions.
- Pass arguments and return values.
- Understand positional, keyword and default arguments.
- Explain local, enclosing and global variable scope.
- Understand the LEGB rule.
- Use `global` and `nonlocal` appropriately.
- Create lists, dictionaries and sets using comprehensions.
- Use functions and comprehensions to process MFG-CP-03 lot and production order data.

**Conclusion:**

Functions help organize reusable logic, scope controls variable accessibility, and comprehensions make collection processing concise. Together, these concepts help build a clean, maintainable and scalable Python application such as MFG-CP-03.

---

**Task Status:** Learning notes prepared. Practical discussion and doubt clarification to be completed before moving to the guided hands-on task.
