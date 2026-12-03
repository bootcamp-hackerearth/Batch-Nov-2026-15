# Python Setup, Variables & Data Types

## 1. Topic Overview

Python is a high-level, interpreted programming language used for application development, automation, scripting, and data processing.

In MFG-CP-03, Python will be used to develop a CLI-based Production Traceability and Lot Genealogy application.

## 2. Python Setup

**What it is:**  
Installing Python and configuring the development environment.

**Why it is used:**
- To write and execute Python programs.
- To manage project dependencies.
- To run and test application code.

**Basic Commands:**

```bash
python --version
python
python main.py
pip --version
```

**Application in MFG-CP-03:**

Used to develop and execute the traceability application.

## 3. Variables

**What it is:**  
A variable is a named reference used to store and access data.

**Example:**

```python
lot_number = "LOT1001"
quantity = 50
product_name = "Engine Assembly"
```

**Why it is used:**
- Stores application data.
- Allows values to be reused and modified.
- Makes programs easier to maintain.

**Variable Naming Rules:**
- Must start with a letter or underscore.
- Cannot start with a number.
- Cannot contain spaces.
- Python keywords cannot be used as variable names.
- Variable names are case-sensitive.

**Application in MFG-CP-03:**

Used to store lot numbers, serial numbers, quantities, product details, and statuses.

## 4. Data Types

Data types define the kind of value a variable holds.

| Data Type | Description | Example |
|---|---|---|
| `str` | Text | `"LOT1001"` |
| `int` | Whole numbers | `100` |
| `float` | Decimal numbers | `45.5` |
| `bool` | True or False | `True` |
| `list` | Ordered, mutable collection | `["LOT1", "LOT2"]` |
| `tuple` | Ordered, immutable collection | `("LOT1", "LOT2")` |
| `set` | Collection of unique values | `{"LOT1", "LOT2"}` |
| `dict` | Key-value pairs | `{"lot": "LOT1001"}` |

### 4.1 String (str)

Stores text values.

```python
product_name = "Engine Assembly"
lot_number = "LOT1001"
```

**Application:** Product names, lot numbers, serial numbers, and status descriptions.

### 4.2 Integer (int)

Stores whole numbers.

```python
quantity = 100
production_count = 50
```

**Application:** Inventory quantity and production count.

### 4.3 Float (float)

Stores decimal numbers.

```python
weight = 45.5
material_cost = 250.75
```

**Application:** Product weight, material measurements, and cost calculations.

### 4.4 Boolean (bool)

Stores either `True` or `False`.

```python
is_released = True
is_quality_approved = False
```

**Application:** Lot release status, quality validation, and approval checks.

### 4.5 List

Stores multiple values in an ordered and mutable collection.

```python
lots = ["LOT1001", "LOT1002", "LOT1003"]
```

**Application:** Managing multiple lots, serial numbers, and shipment records.

### 4.6 Tuple

Stores multiple values in an ordered and immutable collection.

```python
lot_details = ("LOT1001", "Engine Assembly", 100)
```

**Application:** Storing fixed information that should not be modified.

### 4.7 Set

Stores unique values and does not maintain insertion order as a guaranteed sequence.

```python
lot_numbers = {"LOT1001", "LOT1002", "LOT1001"}
print(lot_numbers)
```

**Application:** Removing duplicate lot numbers or serial numbers.

### 4.8 Dictionary (dict)

Stores information using key-value pairs.

```python
product = {
    "lot_number": "LOT1001",
    "product_name": "Engine Assembly",
    "quantity": 100,
    "is_released": True
}
```

**Application:** Maintaining product records, lot information, and genealogy details.

## 5. Checking Data Types

The `type()` function identifies the data type of a variable.

```python
lot_number = "LOT1001"
quantity = 100

print(type(lot_number))
print(type(quantity))
```

**Output:**

```text
<class 'str'>
<class 'int'>
```

**Application:** Validating and understanding the data stored in application variables.

## 6. Python Files

Python source files use the `.py` extension.

**Examples:**

```text
main.py
lot_service.py
product_service.py
recall_report.py
```

**Why it is used:**
- Organizes application code into modules.
- Separates responsibilities.
- Makes code easier to maintain and reuse.

**Application in MFG-CP-03:**

Different Python files will handle lot management, product management, traceability, and reporting.

## 7. Classes and Objects (Basic Understanding)

### Class

**What it is:**  
A class is a blueprint for creating objects.

```python
class Lot:
    pass
```

**Application:** Represents manufacturing entities such as Lot, Product, SerialNumber, and Shipment.

### Object

**What it is:**  
An object is an instance of a class.

```python
lot1 = Lot()
lot2 = Lot()
```

**Application:** Represents individual lots and their associated information.

## 8. Application in MFG-CP-03

| Concept | Practical Usage |
|---|---|
| Variables | Store lot numbers, quantities, and statuses |
| Strings | Store product and serial numbers |
| Integers | Store production quantities |
| Floats | Store weight and measurements |
| Booleans | Manage lot release and quality status |
| Lists | Maintain collections of lots and serial numbers |
| Tuples | Store fixed information |
| Sets | Remove duplicate identifiers |
| Dictionaries | Maintain product and lot records |
| Classes | Model manufacturing entities |
| Python Files | Separate application modules |

## 9. Application Flow

1. Capture raw material details.
2. Assign lot numbers.
3. Create production orders.
4. Map consumed material lots to production.
5. Generate finished product serial numbers.
6. Record quality inspection details.
7. Track shipment information.
8. Perform backward and forward traceability.
9. Generate recall scope reports.
10. Manage lot hold and release operations.

---
