
# Functions, Scope & Comprehensions

## 1. Functions

A function is a reusable block of code that performs a specific task.

**Example:**
```python
def calculate_total(quantity, price):
    return quantity * price

total = calculate_total(10, 50)
print(total)
```

**Key Concepts:**
- `def` is used to define a function.
- Parameters receive input values.
- `return` sends a result back.
- Functions reduce code repetition.

**MFG-CP-03 Application:** Create functions for lot creation, material consumption, shipment recording, and traceability.

## 2. Scope

Scope defines where a variable can be accessed in a program.

**Types of Scope:**
- **Local:** Variable declared inside a function.
- **Global:** Variable declared outside functions.
- **Enclosing:** Variable declared in an outer function and accessed by an inner function.

**Example:**
```python
quantity = 100  # Global variable

def show_quantity():
    lot_number = "LOT1001"  # Local variable
    print(lot_number)
    print(quantity)
```

**MFG-CP-03 Application:** Manage lot quantities, product details, and application data without unwanted variable conflicts.

## 3. Comprehensions

Comprehensions provide a short way to create collections from existing data.

### List Comprehension
```python
quantities = [10, 20, 30, 40]
large_quantities = [q for q in quantities if q > 20]
```

### Dictionary Comprehension
```python
lots = ["LOT1001", "LOT1002"]
lot_status = {lot: "Available" for lot in lots}
```

### Set Comprehension
```python
lot_numbers = ["LOT1", "LOT2", "LOT1"]
unique_lots = {lot for lot in lot_numbers}
```

**MFG-CP-03 Application:** Filter available lots, create lot-status records, and remove duplicate identifiers.

## 4. Quick Summary

| Concept | Purpose |
|---|---|
| Functions | Reuse code and perform specific tasks |
| Scope | Control variable accessibility |
| List Comprehension | Create and filter lists |
| Dictionary Comprehension | Create key-value records |
| Set Comprehension | Create collections of unique values |

## 5. Project Application

These concepts can be used to:
1. Create reusable lot management functions.
2. Calculate material consumption.
3. Filter available lots.
4. Generate lot-status records.
5. Maintain clean and reusable application code.
