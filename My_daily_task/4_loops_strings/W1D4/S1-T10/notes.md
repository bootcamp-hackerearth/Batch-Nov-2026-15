# Loops & String Handling

## Loops

### for Loop
**What it is:**
A loop that iterates over a sequence such as a list, tuple, string, or range.

**Why it is used:**
To execute the same block of code multiple times without repetition.

**Example:**

```python
for i in range(5):
    print(i)
```

**Application in MFG-CP-03:**
- Processing multiple lots
- Iterating through serial numbers
- Displaying traceability records

---

### while Loop

**What it is:**
A loop that continues execution as long as a condition is True.

**Why it is used:**
Useful when the number of iterations is unknown.

**Example:**

```python
count = 1

while count <= 5:
    print(count)
    count += 1
```

**Application in MFG-CP-03:**
- Menu-driven CLI execution
- User input validation
- Repeating operations until exit

---

### break Statement

**What it is:**
Terminates the loop immediately.

**Why it is used:**
To stop processing when a condition is met.

**Example:**

```python
for num in range(10):
    if num == 5:
        break
```

**Application in MFG-CP-03:**
- Exit application menus
- Stop searches after finding a record

---

### continue Statement

**What it is:**
Skips the current iteration and moves to the next iteration.

**Why it is used:**
To ignore unwanted data.

**Example:**

```python
for num in range(5):
    if num == 2:
        continue
    print(num)
```

**Application in MFG-CP-03:**
- Skip invalid records
- Ignore empty user input

---

# String Handling

## String

**What it is:**
A sequence of characters enclosed in quotes.

**Why it is used:**
To store and process textual data.

**Example:**

```python
lot_number = "LOT001"
```

**Application in MFG-CP-03:**
- Lot IDs
- Serial numbers
- Product names
- Shipment references

---

## String Methods

### upper()

Converts text to uppercase.

```python
code = "lot001"
print(code.upper())
```

Output:

```text
LOT001
```

**Usage:**
Standardizing lot and serial numbers.

---

### lower()

Converts text to lowercase.

```python
name = "PRODUCT"
print(name.lower())
```

**Usage:**
Case-insensitive comparisons.

---

### strip()

Removes leading and trailing spaces.

```python
value = " LOT001 "
print(value.strip())
```

**Usage:**
Cleaning user input.

---

### replace()

Replaces a part of a string.

```python
text = "LOT001"
print(text.replace("LOT", "SER"))
```

**Usage:**
Modifying codes and identifiers.

---

### split()

Splits a string into a list.

```python
data = "LOT001,SER001"
print(data.split(","))
```

**Usage:**
Processing imported data records.

---

### join()

Combines multiple strings.

```python
parts = ["LOT", "001"]
print("-".join(parts))
```

**Usage:**
Constructing traceability IDs.

---

# Application in MFG-CP-03

Loops and String Handling will be heavily used for:

1. Generating and validating serial numbers.
2. Processing lot genealogy records.
3. Searching traceability information.
4. Managing order and shipment data.
5. Cleaning and validating user inputs.
6. Building CLI menus and workflows.
7. Formatting reports and outputs.

---
