# S1-T10 – Loops & String Handling

**Project:** MFG-CP-03 – Production Traceability & Lot Genealogy  
**Sprint:** Sprint 1  
**Day:** W1D4 – Loops & String Handling  
**Task ID:** S1-T10  
**Task Type:** Foundation / Learning Task  
**Date:** 19-11-2026

---

## 1. Introduction

Loops and string handling are fundamental concepts in Python programming.

- **Loops** allow a program to execute a set of instructions repeatedly without writing the same code multiple times.
- **String handling** allows a program to create, access, modify, search, and process textual data.

These concepts are important in application development because applications frequently process multiple records and work with text-based information.

In the MFG-CP-03 Production Traceability & Lot Genealogy project, loops and string handling can be used to process lot numbers, serial numbers, production orders, supplier information, and other manufacturing records.

For example, when an operator enters multiple lot numbers, Python can use a loop to process each entry and string methods to remove unnecessary spaces and standardize the input format.

## 2. Loops in Python

### 2.1 What is a loop?

A loop is a programming control structure that repeatedly executes a block of code based on a condition or a sequence of values.

Loops reduce code repetition and make programs easier to maintain.

**Example without a loop:**

```python
print("LOT101")
print("LOT102")
print("LOT103")
```

**Example using a loop:**

```python
for lot in ["LOT101", "LOT102", "LOT103"]:
    print(lot)
```

Both examples produce the same output, but the loop is more efficient when processing a large number of records.

Python mainly provides two types of loops:

1. `for` loop
2. `while` loop

### 2.2 For Loop

A `for` loop is used to iterate over a sequence of elements. It executes the loop body once for each element in the sequence.

Sequences can include lists, tuples, strings, and ranges.

**Syntax:**

```python
for variable in sequence:
    statements
```

**Example:**

```python
lot_numbers = ["LOT101", "LOT102", "LOT103"]

for lot in lot_numbers:
    print(lot)
```

**Output:**

```text
LOT101
LOT102
LOT103
```

**Explanation:**

1. A list named `lot_numbers` contains three lot numbers.
2. The `for` loop takes one element from the list at a time.
3. The current element is assigned to the variable `lot`.
4. The `print()` statement displays the current lot number.
5. The loop stops automatically after processing all elements.

**When to use a for loop:**

- When processing elements in a list.
- When iterating through serial numbers.
- When processing multiple production records.
- When performing an operation on every item in a collection.

### 2.3 While Loop

A `while` loop repeatedly executes a block of code as long as a specified condition evaluates to `True`.

**Syntax:**

```python
while condition:
    statements
```

**Example:**

```python
attempts = 0

while attempts < 3:
    print("Checking serial number")
    attempts += 1
```

**Output:**

```text
Checking serial number
Checking serial number
Checking serial number
```

**Explanation:**

1. The variable `attempts` starts at zero.
2. The condition checks whether `attempts` is less than three.
3. If the condition is true, the loop body executes.
4. `attempts += 1` increases the value by one.
5. When the value reaches three, the condition becomes false and the loop terminates.

**When to use a while loop:**

- When the number of repetitions is not known in advance.
- When repeating an operation until valid input is received.
- When processing continues until a particular condition is satisfied.

**Important:** A while loop must have a condition that eventually becomes false, or a suitable termination statement. Otherwise, it may result in an infinite loop.

### 2.4 Difference Between For and While Loops

| For Loop | While Loop |
|---|---|
| Iterates over a sequence or iterable. | Repeats while a condition is true. |
| Commonly used when processing collections. | Commonly used when repetition depends on a condition. |
| Usually terminates after all elements are processed. | Requires the condition to become false or an explicit termination. |
| Example: processing a list of lot numbers. | Example: repeating input until it is valid. |

### 2.5 The range() Function

The `range()` function generates a sequence of integers. It is commonly used with `for` loops when a specific number of repetitions is required.

**Syntax:**

```python
range(start, stop, step)
```

- `start`: Starting number. Defaults to 0.
- `stop`: Ending boundary. This value is excluded.
- `step`: Difference between consecutive values. Defaults to 1.

**Example 1:**

```python
for number in range(5):
    print(number)
```

**Output:**

```text
0
1
2
3
4
```

**Example 2:**

```python
for number in range(1, 6):
    print(number)
```

**Output:**

```text
1
2
3
4
5
```

**Example 3 – Using step:**

```python
for number in range(2, 11, 2):
    print(number)
```

**Output:**

```text
2
4
6
8
10
```

The ending value is never included in the generated sequence.

### 2.6 Loop Control Statements

Python provides statements that control how loops execute.

#### A. break

The `break` statement immediately terminates the nearest enclosing loop.

**Example:**

```python
lot_numbers = ["LOT101", "LOT102", "LOT103"]

for lot in lot_numbers:
    if lot == "LOT102":
        break

    print(lot)
```

**Output:**

```text
LOT101
```

**Explanation:** When the loop encounters `LOT102`, the condition becomes true and `break` terminates the loop. The remaining elements are not processed.

#### B. continue

The `continue` statement skips the remaining statements in the current iteration and moves to the next iteration.

**Example:**

```python
lot_numbers = ["LOT101", "", "LOT103"]

for lot in lot_numbers:
    if lot == "":
        continue

    print(lot)
```

**Output:**

```text
LOT101
LOT103
```

**Explanation:** The empty entry is skipped, and the loop continues with the next lot number.

#### C. pass

The `pass` statement performs no operation. It is used as a placeholder when a statement is syntactically required but the implementation has not been written yet.

**Example:**

```python
for lot in ["LOT101", "LOT102"]:
    if lot == "LOT102":
        pass

    print(lot)
```

**Output:**

```text
LOT101
LOT102
```

Unlike `break` and `continue`, `pass` does not change the normal flow of the loop.

**Comparison:**

| Statement | Function |
|---|---|
| `break` | Terminates the loop completely. |
| `continue` | Skips the current iteration. |
| `pass` | Does nothing and allows execution to continue normally. |

### 2.7 Nested Loops

A nested loop is a loop placed inside another loop.

The inner loop executes completely for every iteration of the outer loop.

**Example:**

```python
departments = ["Production", "Quality"]

for department in departments:
    for shift in range(1, 3):
        print(department, "Shift", shift)
```

**Output:**

```text
Production Shift 1
Production Shift 2
Quality Shift 1
Quality Shift 2
```

**Explanation:**

- The outer loop processes each department.
- The inner loop processes two shifts for each department.
- The inner loop runs completely before the outer loop moves to the next department.

Nested loops are useful when working with related groups of data, but excessive nesting can make code harder to understand and maintain.

---

## 3. String Handling in Python

### 3.1 What is a String?

A string is a sequence of characters used to represent text.

Strings can contain letters, numbers, spaces, and special characters.

Strings are created using single quotes, double quotes, or triple quotes.

**Examples:**

```python
name = 'Production'
lot_number = "LOT101"
description = """Production lot information"""
```

In MFG-CP-03, strings can represent:

- Lot numbers.
- Serial numbers.
- Production order IDs.
- Supplier names.
- Customer information.
- Product descriptions.

### 3.2 String Indexing

Indexing is used to access an individual character from a string using its position.

Python uses zero-based indexing, meaning the first character has index `0`.

**Example:**

```python
serial_number = "SN20260001"

print(serial_number[0])
print(serial_number[1])
print(serial_number[2])
```

**Output:**

```text
S
N
2
```

**Positive indexing:**

Characters are accessed from left to right, starting at index zero.

**Negative indexing:**

Characters can also be accessed from right to left using negative indexes.

```python
serial_number = "SN20260001"

print(serial_number[-1])
print(serial_number[-2])
```

**Output:**

```text
1
0
```

### 3.3 String Slicing

Slicing is used to extract a portion of a string.

**Syntax:**

```python
string[start:end:step]
```

- `start`: Index where extraction begins.
- `end`: Index where extraction stops (excluded).
- `step`: Number of positions to move between characters.

**Example:**

```python
serial_number = "SN20260001"

print(serial_number[0:2])
print(serial_number[2:6])
```

**Output:**

```text
SN
2026
```

**Additional examples:**

```python
text = "TRACEABILITY"

print(text[:5])
print(text[5:])
print(text[-5:])
```

**Output:**

```text
TRACE
ABILITY
ILITY
```

Slicing is useful when extracting prefixes, years, or other structured portions of identifiers.

### 3.4 Common String Methods

Python provides built-in string methods that help process and manipulate text.

#### A. strip()

Removes leading and trailing whitespace from a string.

```python
lot = "  LOT101  "

print(lot.strip())
```

Output:

```text
LOT101
```

#### B. upper()

Converts all alphabetic characters to uppercase.

```python
lot = "lot101"

print(lot.upper())
```

Output:

```text
LOT101
```

#### C. lower()

Converts all alphabetic characters to lowercase.

```python
name = "PRODUCTION"

print(name.lower())
```

Output:

```text
production
```

#### D. replace()

Replaces occurrences of a specified substring with another substring.

```python
lot = "LOT-101"

print(lot.replace("-", ""))
```

Output:

```text
LOT101
```

#### E. split()

Splits a string into a list using a specified separator.

```python
lots = "LOT101,LOT102,LOT103"

print(lots.split(","))
```

Output:

```text
['LOT101', 'LOT102', 'LOT103']
```

#### F. join()

Combines elements of an iterable into a single string using a specified separator.

```python
lots = ["LOT101", "LOT102", "LOT103"]

result = "-".join(lots)

print(result)
```

Output:

```text
LOT101-LOT102-LOT103
```

#### G. startswith()

Checks whether a string begins with a specified prefix.

```python
lot = "LOT101"

print(lot.startswith("LOT"))
```

Output:

```text
True
```

#### H. endswith()

Checks whether a string ends with a specified suffix.

```python
filename = "report.pdf"

print(filename.endswith(".pdf"))
```

Output:

```text
True
```

#### I. isdigit()

Checks whether all characters in a string are digits.

```python
value = "12345"

print(value.isdigit())
```

Output:

```text
True
```

It returns `False` if the string contains non-digit characters or is empty.

#### J. isalnum()

Checks whether all characters are alphabetic or numeric, with no spaces or punctuation.

```python
value = "LOT101"

print(value.isalnum())
```

Output:

```text
True
```

#### K. find()

Returns the index of the first occurrence of a specified substring. Returns `-1` if the substring is not found.

```python
text = "PRODUCTION LOT"

print(text.find("LOT"))
```

Output:

```text
11
```

### 3.5 String Immutability

Strings in Python are immutable. This means that once a string is created, its individual characters cannot be modified directly.

**Example:**

```python
name = "lot101"

name.upper()

print(name)
```

**Output:**

```text
lot101
```

The original string remains unchanged because `upper()` returns a new string.

To store the modified result, assign it back to a variable.

```python
name = name.upper()

print(name)
```

**Output:**

```text
LOT101
```

This concept is important when processing identifiers because string methods return new values rather than directly modifying the original string.

### 3.6 String Concatenation

Concatenation means joining two or more strings together using the `+` operator.

**Example:**

```python
prefix = "LOT"
number = "101"

lot_number = prefix + number

print(lot_number)
```

**Output:**

```text
LOT101
```

Another way to construct strings is using f-strings.

```python
prefix = "LOT"
number = 101

lot_number = f"{prefix}{number}"

print(lot_number)
```

**Output:**

```text
LOT101
```

F-strings are useful when combining text with variable values.

---

## 4. Combining Loops and String Handling

Loops and string methods can be used together to process multiple text records.

For example, a manufacturing system may receive several lot numbers containing unnecessary spaces or inconsistent capitalization.

Instead of cleaning each value manually, a loop can process every entry.

**Example:**

```python
lot_numbers = [" lot101 ", "Lot102", " LOT103 "]

cleaned_lots = []

for lot in lot_numbers:
    clean_lot = lot.strip().upper()
    cleaned_lots.append(clean_lot)

print(cleaned_lots)
```

**Output:**

```text
['LOT101', 'LOT102', 'LOT103']
```

**Explanation:**

1. A list stores the original lot numbers.
2. The `for` loop accesses each lot number.
3. `strip()` removes unnecessary spaces.
4. `upper()` converts the value to uppercase.
5. `append()` adds the cleaned value to a new list.

This approach is useful for standardizing input before storing or processing manufacturing records.

---

## 5. Practical Application in MFG-CP-03

MFG-CP-03 focuses on production traceability and lot genealogy. The system needs to record lot numbers, serial numbers, production orders, and relationships between manufacturing records.

Loops and string handling support these activities.

| Python Concept | Application in MFG-CP-03 |
|---|---|
| `for` loop | Processing multiple lot numbers or serial records. |
| `while` loop | Repeating an input process until valid information is received. |
| `range()` | Repeating an operation a specified number of times. |
| `break` | Stopping a search when a required record is found. |
| `continue` | Skipping empty or unwanted records. |
| `strip()` | Removing unwanted spaces from lot or serial number inputs. |
| `upper()` | Standardizing identifiers to uppercase. |
| `split()` | Separating multiple identifiers entered in one string. |
| `join()` | Combining multiple identifiers into a formatted string. |
| `startswith()` | Checking whether an identifier follows an expected prefix. |
| `isdigit()` | Checking whether a portion of an identifier contains only digits. |
| String slicing | Extracting a prefix or other part of a serial number. |

### Practical Example – Cleaning and Validating Lot Number Inputs

The following example demonstrates how loops and string methods can be combined to clean and perform basic checks on lot number inputs.

```python
lot_numbers = [
    " lot101 ",
    "LOT102",
    "",
    " lot103 ",
    "12345"
]

valid_lots = []

for lot in lot_numbers:

    # Remove leading and trailing spaces
    lot = lot.strip()

    # Skip empty entries
    if not lot:
        continue

    # Convert the lot number to uppercase
    lot = lot.upper()

    # Check whether the lot number starts with LOT
    if lot.startswith("LOT"):
        valid_lots.append(lot)

print("Valid lot numbers:", valid_lots)
```

**Output:**

```text
Valid lot numbers: ['LOT101', 'LOT102', 'LOT103']
```

**Explanation:**

1. The program receives a collection of lot numbers.
2. The `for` loop processes each entry.
3. `strip()` removes unnecessary spaces.
4. The `if not lot` condition identifies empty entries.
5. `continue` skips empty entries.
6. `upper()` standardizes the identifier.
7. `startswith()` checks whether the identifier begins with `LOT`.
8. `append()` stores the accepted values in a separate list.

**Project relevance:** This demonstrates a basic input-cleaning approach that can help maintain consistent lot identifiers. Actual project validation must follow the defined business rules and identifier formats.

---

## 6. Common Mistakes and Best Practices

### 6.1 Common Mistakes

**1. Forgetting to update the while loop condition**

If the condition never becomes false, the program may enter an infinite loop.

**2. Incorrect indentation**

Python uses indentation to define the body of a loop. Incorrect indentation can cause syntax errors or unexpected execution.

**3. Confusing break and continue**

`break` terminates the loop, whereas `continue` skips only the current iteration.

**4. Using an invalid string index**

Accessing an index outside the string's valid range raises an `IndexError`.

**5. Forgetting that the slicing end index is excluded**

For example, `text[0:4]` extracts indexes 0, 1, 2, and 3, not 4.

**6. Assuming string methods modify the original string**

Methods such as `upper()`, `lower()`, and `replace()` return new strings. Their results must be assigned if they need to be retained.

### 6.2 Best Practices

- Use `for` loops when processing collections of records.
- Use `while` loops when repetition depends on a condition.
- Make sure while loops have a proper termination condition.
- Use meaningful variable names.
- Apply string cleaning before processing user-provided text.
- Validate identifiers according to the project's actual business rules.
- Avoid unnecessary nested loops when simpler approaches are possible.
- Keep code properly indented and readable.

---

## 7. Key Terms

| Term | Meaning |
|---|---|
| Loop | A structure that repeatedly executes code. |
| Iteration | One execution of a loop. |
| Iterable | An object that can be iterated over, such as a list or string. |
| Indexing | Accessing a character using its position. |
| Slicing | Extracting a portion of a string. |
| String method | A built-in operation used to process strings. |
| Immutable | An object that cannot be modified directly after creation. |
| Concatenation | Joining two or more strings. |
| Nested loop | A loop placed inside another loop. |
| Input cleaning | Removing unwanted characters or standardizing input data. |
| Validation | Checking whether data follows specified rules. |

---

## 8. Quick Revision

1. Python has two main loop types: `for` and `while`.
2. A `for` loop iterates over a sequence or iterable.
3. A `while` loop continues as long as its condition is true.
4. `range()` generates a sequence of integers.
5. `break` terminates a loop.
6. `continue` skips the current iteration.
7. `pass` acts as a placeholder and performs no operation.
8. Strings are sequences of characters.
9. Python uses zero-based indexing.
10. Slicing extracts a portion of a string.
11. Strings are immutable.
12. Methods such as `strip()`, `upper()`, `split()`, and `replace()` help process textual data.
13. Loops and string handling can be combined to clean and process multiple lot and serial number records.

---

## 9. Learning Outcome

After studying this topic, I understand how Python loops are used to perform repetitive operations and how string methods are used to process textual information.

I can distinguish between `for` and `while` loops, explain the purpose of loop control statements, access and extract characters from strings, and use common string methods to clean and standardize input.

In MFG-CP-03, these concepts will help process multiple lot numbers, serial numbers, and production records while maintaining consistent input formats and supporting reliable traceability.

## 10. Doubts / Points for Discussion

- When should a `for` loop be preferred over a `while` loop?
- What is the difference between `break`, `continue`, and `pass`?
- Why are Python strings immutable?
- What is the difference between indexing and slicing?
- How can string methods be used to validate manufacturing identifiers?
- How should invalid or duplicate lot numbers be handled according to project business rules?

---

**End of S1-T10 Notes**