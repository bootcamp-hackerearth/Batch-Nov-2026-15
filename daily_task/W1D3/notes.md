# Python Setup, Variables & Data Types

**Project:** MFG-CP-03 – Production Traceability & Lot Genealogy  
**Sprint:** Sprint 1  
**Task ID:** S1-T07  
**Day:** W1D3  
**Category:** Foundation / Learning Task

---

## 1. Topic Overview

Python is a high-level, interpreted programming language used for application development, automation, scripting and data processing.

Python has simple and readable syntax, making it suitable for beginners as well as professional application development.

In MFG-CP-03, Python will be used to develop a CLI-based Production Traceability and Lot Genealogy application.

The application will manage manufacturing information such as production orders, material lots, serial numbers, quality inspection records, shipments and traceability reports.

## 2. Python Setup

### What it is

Python setup involves installing Python and configuring the development environment required to write, execute and test Python programs.

### Why it is used

- To write and execute Python programs.
- To manage project dependencies and external libraries.
- To run and test application code.
- To organize the development environment.

### Basic Commands

Check Python version:

```bash
python --version
```

Open Python interactive interpreter (REPL):

```bash
python
```

Run a Python file:

```bash
python main.py
```

Check pip version:

```bash
pip --version
```

### Virtual Environment

A virtual environment provides an isolated environment for installing project-specific Python packages.

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### Application in MFG-CP-03

Python will be used to develop and execute the production traceability application. A virtual environment will help maintain project dependencies separately and avoid conflicts between package versions.

## 3. Variables

### What it is

A variable is a named reference used to store and access data in a program.

Python automatically determines the data type based on the assigned value.

### Example

```python
lot_number = "LOT1001"
quantity = 50
product_name = "Engine Assembly"
```

### Why it is used

- Stores application data.
- Allows values to be reused and modified.
- Makes programs easier to maintain.
- Helps manage information throughout the application.

### Variable Naming Rules

1. Must start with a letter or underscore.
2. Cannot start with a number.
3. Cannot contain spaces.
4. Python keywords cannot be used as variable names.
5. Variable names are case-sensitive.

### Application in MFG-CP-03

Variables will store lot numbers, serial numbers, quantities, product details, production order IDs and statuses.

For example, `lot_number` can store the unique identification of a manufacturing lot, while `quantity` can store the number of units produced.

## 4. Data Types

### What it is

Data types define the kind of value a variable holds. Python provides several built-in data types to store and organize different kinds of information.

### Common Python Data Types

| Data Type | Description | Example |
|---|---|---|
| str | Text | `"LOT1001"` |
| int | Whole numbers | `100` |
| float | Decimal numbers | `45.5` |
| bool | True or False | `True` |
| list | Ordered, mutable collection | `["LOT1", "LOT2"]` |
| tuple | Ordered, immutable collection | `("LOT1", "LOT2")` |
| set | Collection of unique values | `{"LOT1", "LOT2"}` |
| dict | Key-value pairs | `{"lot": "LOT1001"}` |

### 4.1 String (str)

**What it is:** Stores text values enclosed within single or double quotation marks.

```python
product_name = "Engine Assembly"
lot_number = "LOT1001"
```

**Application:** Used to store product names, lot numbers, serial numbers, supplier names and status descriptions.

### 4.2 Integer (int)

**What it is:** Stores whole numbers without decimal values.

```python
quantity = 100
production_count = 50
```

**Application:** Used to store inventory quantities, production counts and numerical identifiers.

### 4.3 Float (float)

**What it is:** Stores numbers containing decimal values.

```python
weight = 45.5
material_cost = 250.75
```

**Application:** Used to store product weight, material measurements and cost calculations.

### 4.4 Boolean (bool)

**What it is:** Stores either `True` or `False`.

```python
is_released = True
is_quality_approved = False
```

**Application:** Used for lot release status, quality validation, approval checks and hold status.

### 4.5 List

**What it is:** Stores multiple values in an ordered and mutable collection. Mutable means the elements can be added, removed or modified.

```python
lots = ["LOT1001", "LOT1002", "LOT1003"]

lots.append("LOT1004")
```

**Application:** Used to manage collections of lots, serial numbers and shipment records.

### 4.6 Tuple

**What it is:** Stores multiple values in an ordered and immutable collection. Immutable means the elements cannot be modified after creation.

```python
lot_details = ("LOT1001", "Engine Assembly", 100)
```

**Application:** Can be used to store fixed information that should not be modified during program execution.

### 4.7 Set

**What it is:** Stores unique values and does not guarantee insertion order.

```python
lot_numbers = {"LOT1001", "LOT1002", "LOT1001"}

print(lot_numbers)
```

Duplicate values are automatically removed.

**Application:** Useful for removing duplicate lot numbers or serial numbers and maintaining unique identifiers.

### 4.8 Dictionary (dict)

**What it is:** Stores information using key-value pairs. Each key is used to access its corresponding value.

```python
product = {
    "lot_number": "LOT1001",
    "product_name": "Engine Assembly",
    "quantity": 100,
    "is_released": True
}

print(product["lot_number"])
```

**Application:** Used to maintain structured product records, lot information, production details and genealogy data.

## 5. Checking Data Types

### What it is

The `type()` function identifies the data type of a variable.

### Example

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

### Why it is used

- To identify the type of data stored in a variable.
- To understand how values are handled in Python.
- To identify potential data type mismatches.

### Application in MFG-CP-03

It helps understand and validate the types of values used in manufacturing records, such as lot numbers, quantities and product information.

## 6. Python Files

### What it is

Python source files use the `.py` extension. They contain Python code and can be executed or imported into other Python files.

### Examples

```text
main.py
lot_service.py
product_service.py
recall_report.py
```

### Why it is used

- Organizes application code into separate modules.
- Separates different responsibilities.
- Makes code easier to maintain and reuse.
- Helps manage larger applications.

### Application in MFG-CP-03

Different Python files can handle different application responsibilities:

- `main.py` – Main entry point of the application.
- `lot_service.py` – Lot management operations.
- `product_service.py` – Product-related operations.
- `recall_report.py` – Recall scope and traceability reports.

## 7. Classes and Objects (Basic Understanding)

### 7.1 Class

**What it is:**

A class is a blueprint or template used to create objects. It defines the properties and behaviours that its objects can have.

**Example:**

```python
class Lot:
    pass
```

### Application in MFG-CP-03

Classes can represent manufacturing entities such as Lot, Product, SerialNumber, ProductionOrder and Shipment.

### 7.2 Object

**What it is:**

An object is an instance of a class. It represents an individual entity created using that class.

**Example:**

```python
class Lot:
    pass

lot1 = Lot()
lot2 = Lot()
```

Here, `lot1` and `lot2` are two separate objects created from the `Lot` class.

### Application in MFG-CP-03

Individual manufacturing lots can be represented as objects, with each object maintaining its own lot information and related properties.

## 8. Application in MFG-CP-03

The concepts learned in Python form the foundation for developing the production traceability application.

| Concept | Practical Usage |
|---|---|
| Python Setup | Configure the development environment |
| Variables | Store lot numbers, quantities and statuses |
| Strings | Store product names and serial numbers |
| Integers | Store production quantities |
| Floats | Store weights and measurements |
| Booleans | Manage lot release and quality status |
| Lists | Maintain collections of lots and serial numbers |
| Tuples | Store fixed information |
| Sets | Remove duplicate identifiers |
| Dictionaries | Maintain product and lot records |
| Classes | Model manufacturing entities |
| Objects | Represent individual manufacturing records |
| Python Files | Separate application modules |

## 9. MFG-CP-03 Application Flow

The Production Traceability and Lot Genealogy application follows a manufacturing information flow:

1. **Capture Raw Material Details:** Record incoming raw material information and supplier details.
2. **Assign Lot Numbers:** Assign unique identification numbers to incoming material lots.
3. **Create Production Orders:** Record production orders and their requirements.
4. **Map Consumed Material Lots:** Link the raw material lots used in each production order.
5. **Generate Finished Product Serial Numbers:** Assign unique serial numbers to finished products.
6. **Record Quality Inspection Details:** Maintain inspection results and quality approval information.
7. **Track Shipment Information:** Record finished product shipment details.
8. **Perform Traceability:** Identify the materials used in a product (backward traceability) and products affected by a material lot (forward traceability).
9. **Generate Recall Scope Reports:** Identify affected products and lots during a recall.
10. **Manage Lot Hold and Release:** Control whether lots are available for production or shipment.

## 10. Key Takeaways

1. Python provides the programming foundation for developing the MFG-CP-03 application.
2. Variables are used to store and manage application data.
3. Data types determine how different values are represented and handled.
4. Lists, tuples, sets and dictionaries help organize manufacturing information.
5. Classes and objects help represent real-world manufacturing entities.
6. Python files allow the application to be divided into manageable modules.
7. Understanding these fundamentals makes it easier to implement production traceability and lot genealogy features.

## 11. Conclusion

Python Setup, Variables and Data Types are fundamental concepts required for developing the MFG-CP-03 Production Traceability and Lot Genealogy application.

Understanding these concepts helps in organizing application data, representing manufacturing entities and structuring the application into separate modules.

These fundamentals will be useful in subsequent implementation tasks involving production orders, lot management, serial number tracking, quality inspection, backward and forward traceability, and recall reporting.