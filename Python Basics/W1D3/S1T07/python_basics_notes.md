
# Python Basics – Variables & Data Types

## 1. Variables
- Variables are named containers used to store data.
- Created using the assignment operator (`=`).
- No need to declare the data type explicitly.

**Example:**
```python
product = "Laptop"
quantity = 500
lot_id = "LOT1001"
```

**Project Usage:**
- Store product names, lot numbers, quantities, etc.

## 2. Data Types
Data types define the kind of value stored in a variable.

| Data Type | Description | Example |
|---|---|---|
| int | Whole numbers | `quantity = 500` |
| float | Decimal numbers | `weight = 2.5` |
| str | Text values | `lot_id = "LOT1001"` |
| bool | True / False | `is_approved = True` |
| list | Multiple values | `stages = ["Cutting", "Assembly"]` |
| tuple | Immutable collection | `details = ("LOT1", 500)` |
| dict | Key-value pairs | `lot = {"id": "LOT1"}` |
| set | Unique values | `ids = {101, 102, 103}` |

## 3. Checking Data Types
- `type()` is used to identify a variable's data type.

```python
quantity = 500
print(type(quantity))  # int
```

## 4. Type Conversion
- Converting one data type into another.
- Common functions: `int()`, `float()`, `str()`, `bool()`.

```python
quantity = "500"
quantity = int(quantity)
```

## 5. User Input
- `input()` is used to receive input from users.
- Input is always received as a string.

```python
lot_id = input("Enter lot ID: ")
```

## 6. Application in Production Tracer
- Variables → Store lot numbers, product details and quantities.
- Strings → Identify products, suppliers and lots.
- Integers / Floats → Store quantities and measurements.
- Booleans → Track approval and production status.
- Lists → Maintain multiple production stages.
- Dictionaries → Represent complete lot details using key-value pairs.
- Type conversion → Handle incoming data in the correct format.

**Conclusion:** Python basics help us represent, process and manage production and lot-related information in the Production Tracer system.
