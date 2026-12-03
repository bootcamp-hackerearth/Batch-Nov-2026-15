# S1-T14 – Lists, Tuples, Sets & Dictionaries

## 1. Topic Overview

Python provides four commonly used built-in data structures:

1. Lists
2. Tuples
3. Sets
4. Dictionaries

These structures help us store, organize, access and manipulate multiple values in a program.

For example, in a manufacturing application, we may need to:
- Store multiple production orders.
- Maintain a fixed set of manufacturing statuses.
- Avoid duplicate serial numbers.
- Store details of individual lots using field names.

Each data structure handles these requirements differently.

---

## 2. Lists

### 2.1 What is a List?

A list is an ordered and changeable collection of elements.

Lists allow duplicate values and can contain different data types.

A list is created using square brackets `[]`.

Example:

```python
production_orders = [101, 102, 103, 104]
```

A list can also contain different data types:

```python
details = ["LOT-001", 500, 25.5, True]
```

### 2.2 Important Characteristics

- Ordered: Elements maintain their sequence.
- Mutable: Elements can be modified after creation.
- Allows duplicates: The same value can appear multiple times.
- Indexed: Elements can be accessed using their position.
- Supports different data types.

### 2.3 Accessing List Elements

Python uses zero-based indexing.

```python
lots = ["LOT-001", "LOT-002", "LOT-003"]

print(lots[0])
print(lots[1])
print(lots[-1])
```

Output:

```text
LOT-001
LOT-002
LOT-003
```

Negative indexing starts from the end of the list.

### 2.4 Common List Operations

**Adding elements**

```python
lots.append("LOT-004")
```

Adds an element to the end.

```python
lots.insert(1, "LOT-NEW")
```

Inserts an element at a specified position.

**Removing elements**

```python
lots.remove("LOT-002")
```

Removes the first matching value.

```python
lots.pop()
```

Removes and returns the last element.

**Updating elements**

```python
lots[0] = "LOT-UPDATED"
```

Replaces the element at index 0.

**Other useful operations**

```python
len(lots)
lots.sort()
lots.reverse()
lots.clear()
```

- `len()` returns the number of elements.
- `sort()` sorts the list.
- `reverse()` reverses the list in place.
- `clear()` removes all elements.

### 2.5 When Should Lists Be Used?

Use lists when:
- You need to maintain multiple records.
- The collection needs to be modified.
- Order matters.
- Duplicate values are acceptable.

### 2.6 MFG-CP-03 Application

A list can store the serial numbers produced by a production order.

```python
produced_serials = [
    "FG-001",
    "FG-002",
    "FG-003"
]

produced_serials.append("FG-004")

print(produced_serials)
```

This allows the application to maintain and update a collection of finished-goods serial numbers.

---

## 3. Tuples

### 3.1 What is a Tuple?

A tuple is an ordered collection that cannot be changed after creation.

Tuples are created using parentheses `()`.

Example:

```python
production_details = (501, 201, 100)
```

### 3.2 Important Characteristics

- Ordered: Elements maintain their sequence.
- Immutable: Elements cannot be changed after creation.
- Allows duplicates.
- Supports indexing.
- Can contain different data types.

### 3.3 Accessing Tuple Elements

```python
production_details = (501, 201, 100)

print(production_details[0])
print(production_details[1])
print(production_details[2])
```

Output:

```text
501
201
100
```

### 3.4 Tuple Immutability

Once a tuple is created, its elements cannot be reassigned.

```python
production_details = (501, 201, 100)

# This will raise a TypeError:
production_details[0] = 502
```

If we need a modified tuple, we create a new one.

```python
updated_details = (502, 201, 100)
```

### 3.5 Common Tuple Operations

```python
details = (501, 201, 100, 501)

print(len(details))
print(details.count(501))
print(details.index(201))
```

- `len()` returns the number of elements.
- `count()` counts occurrences of a value.
- `index()` returns the position of the first matching value.

### 3.6 Single-Element Tuple

A comma is necessary when creating a tuple containing only one element.

```python
single_value = (100,)

print(type(single_value))
```

Without the comma, `(100)` is simply an integer expression.

### 3.7 Tuple Unpacking

Tuple unpacking allows us to assign tuple elements to separate variables.

```python
production_order = (501, 201, 100)

po_id, item_id, qty_planned = production_order

print(po_id)
print(item_id)
print(qty_planned)
```

### 3.8 When Should Tuples Be Used?

Use tuples when:
- Data should remain unchanged.
- You need to group related values.
- You want to return multiple values from a function.
- You need a fixed sequence of values.

### 3.9 MFG-CP-03 Application

A tuple can represent a fixed collection of production order details.

```python
production_summary = (501, 201, 100, "COMPLETED")

po_id, item_id, quantity, status = production_summary

print(f"Production Order: {po_id}")
print(f"Item: {item_id}")
print(f"Quantity: {quantity}")
print(f"Status: {status}")
```

This example groups related values together. In the actual application, a `ProductionOrder` dataclass is more descriptive when named fields are required.

---

## 4. Sets

### 4.1 What is a Set?

A set is an unordered collection of unique elements.

Sets are created using curly braces `{}` or the `set()` constructor.

Example:

```python
serial_numbers = {
    "FG-001",
    "FG-002",
    "FG-003"
}
```

### 4.2 Important Characteristics

- Unordered: Elements do not have a guaranteed position.
- Mutable: Elements can be added or removed.
- No duplicate elements.
- Does not support indexing.
- Useful for membership testing and removing duplicates.

### 4.3 Duplicate Removal

A set automatically removes duplicate values.

```python
serial_numbers = [
    "FG-001",
    "FG-002",
    "FG-001",
    "FG-003"
]

unique_serials = set(serial_numbers)

print(unique_serials)
```

The duplicate `FG-001` is stored only once.

The displayed order may vary.

### 4.4 Common Set Operations

**Adding elements**

```python
serials = {"FG-001", "FG-002"}

serials.add("FG-003")
```

**Removing elements**

```python
serials.remove("FG-001")
```

Raises a `KeyError` if the element does not exist.

```python
serials.discard("FG-999")
```

Does not raise an error if the element is missing.

**Checking membership**

```python
print("FG-002" in serials)
```

Returns `True` if the value exists.

### 4.5 Mathematical Set Operations

Python supports mathematical operations on sets.

**Union**

Combines elements from both sets.

```python
a = {1, 2, 3}
b = {3, 4, 5}

print(a | b)
```

Result:

```text
{1, 2, 3, 4, 5}
```

**Intersection**

Returns common elements.

```python
print(a & b)
```

Result:

```text
{3}
```

**Difference**

Returns elements present in the first set but not the second.

```python
print(a - b)
```

Result:

```text
{1, 2}
```

**Symmetric Difference**

Returns elements present in either set, but not both.

```python
print(a ^ b)
```

Result:

```text
{1, 2, 4, 5}
```

### 4.6 Empty Set

Use `set()` to create an empty set.

```python
empty_set = set()
```

Using `{}` creates an empty dictionary, not an empty set.

### 4.7 When Should Sets Be Used?

Use sets when:
- Duplicate values should be eliminated.
- You need to check whether an element exists.
- You need to compare two collections.
- You want to identify common or different values.

### 4.8 MFG-CP-03 Application

Sets can help identify duplicate serial numbers during validation.

```python
serial_numbers = [
    "FG-001",
    "FG-002",
    "FG-003",
    "FG-001"
]

unique_serials = set(serial_numbers)

if len(serial_numbers) != len(unique_serials):
    print("Duplicate serial numbers detected.")
else:
    print("All serial numbers are unique.")
```

This is a useful validation example. A real application would also enforce uniqueness in its persistent storage layer.

---

## 5. Dictionaries

### 5.1 What is a Dictionary?

A dictionary stores information as key-value pairs.

It is created using curly braces `{}`.

Example:

```python
lot = {
    "lot_id": 101,
    "lot_number": "LOT-2026-001",
    "quantity": 500,
    "status": "RECEIVED"
}
```

Here:
- `lot_id` is a key.
- `101` is its value.
- `lot_number` is a key.
- `LOT-2026-001` is its value.

### 5.2 Important Characteristics

- Stores key-value pairs.
- Mutable: Values can be added, modified or removed.
- Keys must be unique.
- Values can be duplicated.
- Preserves insertion order in modern Python.
- Values are accessed using their keys.

### 5.3 Accessing Dictionary Values

