# S1-T19 – Collections Module & Sorting

**Project:** MFG-CP-03 – Production Traceability & Lot Genealogy  
**Sprint:** 1  
**Week/Day:** W2D2  
**Task:** S1-T19 – Foundation / Learning Task  
**Topic:** Collections Module & Sorting

---

## 1. Introduction to the Collections Module

Python provides built-in data structures such as lists, tuples, sets, and dictionaries. These structures are useful for storing and managing data.

The `collections` module provides specialized container data types that extend the functionality of Python's basic data structures.

It helps with:

- Counting repeated elements.
- Grouping related records.
- Managing data with default values.
- Maintaining ordered collections.
- Adding and removing elements efficiently from both ends.

**Importing the module:**

```python
import collections
```

Importing a specific class:

```python
from collections import Counter
```

### Application in MFG-CP-03

The manufacturing traceability application handles different types of records, including lots, production orders, serial numbers, and shipments.

The collections module can help count lot statuses, group production orders, maintain recent activity records, and organize manufacturing data.

---

## 2. Important Classes in the Collections Module

### 2.1 Counter

`Counter` is used to count the frequency of elements in an iterable such as a list or tuple.

**Example:**

```python
from collections import Counter

statuses = [
    "RECEIVED",
    "RELEASED",
    "RECEIVED",
    "HOLD",
    "RELEASED",
    "RECEIVED"
]

status_count = Counter(statuses)

print(status_count)
print(status_count["RECEIVED"])
```

**Output:**

```text
Counter({'RECEIVED': 3, 'RELEASED': 2, 'HOLD': 1})
3
```

**Important points:**

- `Counter()` counts how many times each element appears.
- It behaves like a dictionary containing elements and their counts.
- It is useful for frequency analysis.

**MFG-CP-03 application:**

Counter can calculate the number of lots in different statuses, such as RECEIVED, RELEASED, HOLD, IN_PRODUCTION, and CONSUMED.

### 2.2 defaultdict

`defaultdict` is a dictionary subclass that automatically provides a default value when a missing key is accessed.

In a normal dictionary, accessing a missing key raises a `KeyError`.

**Normal dictionary example:**

```python
production = {}

production["ITEM101"].append("PO001")
```

This raises a `KeyError` because `ITEM101` does not exist.

**Using defaultdict:**

```python
from collections import defaultdict

production = defaultdict(list)

production["ITEM101"].append("PO001")
production["ITEM101"].append("PO002")
production["ITEM102"].append("PO003")

print(dict(production))
```

**Output:**

```text
{
    'ITEM101': ['PO001', 'PO002'],
    'ITEM102': ['PO003']
}
```

**Common default values:**

| Declaration | Default value |
|---|---|
| `defaultdict(list)` | Empty list |
| `defaultdict(int)` | 0 |
| `defaultdict(set)` | Empty set |

**MFG-CP-03 application:**

It can group production orders by item ID or group serial numbers by production order without manually initializing each list.

### 2.3 OrderedDict

`OrderedDict` is a dictionary implementation that provides additional operations for managing key order.

**Example:**

```python
from collections import OrderedDict

production_steps = OrderedDict()

production_steps["STEP1"] = "Material Preparation"
production_steps["STEP2"] = "Assembly"
production_steps["STEP3"] = "Quality Inspection"

print(production_steps)
```

It maintains insertion order.

An additional operation is `move_to_end()`, which moves a key to the end.

```python
production_steps.move_to_end("STEP1")

print(production_steps)
```

**Important points:**

- Normal dictionaries also preserve insertion order in Python 3.7 and later.
- OrderedDict is not necessary just to preserve insertion order.
- It provides additional ordering operations.

**MFG-CP-03 application:**

It can be useful when managing specially ordered manufacturing process steps. However, the current project does not necessarily require it.

### 2.4 deque

`deque` stands for double-ended queue.

It allows elements to be added and removed efficiently from both ends.

**Example:**

```python
from collections import deque

activities = deque()

activities.append("Lot Received")
activities.append("Production Started")
activities.append("Quality Inspection")

activities.appendleft("Shipment Created")

print(activities)

activities.pop()
activities.popleft()

print(activities)
```

**Important operations:**

| Operation | Purpose |
|---|---|
| `append()` | Add an element to the right |
| `appendleft()` | Add an element to the left |
| `pop()` | Remove an element from the right |
| `popleft()` | Remove an element from the left |

A deque can also have a maximum size using `maxlen`.

```python
from collections import deque

recent_events = deque(maxlen=3)

recent_events.append("Lot Received")
recent_events.append("Production Started")
recent_events.append("Inspection Completed")
recent_events.append("Shipment Created")

print(recent_events)
```

**Output:**

```text
deque(['Production Started', 'Inspection Completed', 'Shipment Created'], maxlen=3)
```

When the maximum size is exceeded, the oldest entry is automatically removed from the opposite end.

**MFG-CP-03 application:**

Deque can maintain a recent activity history or a queue of manufacturing events waiting to be processed.

### 2.5 namedtuple

`namedtuple` creates lightweight tuple-like objects whose fields can be accessed using names instead of numeric indexes.

**Without namedtuple:**

```python
serial = ("FG001", 101, "PRODUCED")

print(serial[0])
print(serial[1])
```

The meaning of each index must be remembered.

**Using namedtuple:**

```python
from collections import namedtuple

Serial = namedtuple(
    "Serial",
    ["serial_no", "item_id", "status"]
)

serial = Serial("FG001", 101, "PRODUCED")

print(serial.serial_no)
print(serial.item_id)
print(serial.status)
```

**Important points:**

- Fields can be accessed using meaningful names.
- It is immutable like a regular tuple.
- It is useful for lightweight records.

**MFG-CP-03 application:**

It can represent read-only serial summaries or report rows. The project's existing `Serial` dataclass is more suitable for its main model because dataclasses offer greater flexibility.

---

## 3. Understanding Sorting in Python

Sorting means arranging data in a particular order, such as ascending or descending order.

Python provides two commonly used approaches:

1. `sorted()`
2. `.sort()`

### 3.1 sorted()

`sorted()` returns a new sorted list without modifying the original collection.

**Example:**

```python
quantities = [50, 20, 100, 10, 75]

sorted_quantities = sorted(quantities)

print("Original:", quantities)
print("Sorted:", sorted_quantities)
```

**Output:**

```text
Original: [50, 20, 100, 10, 75]
Sorted: [10, 20, 50, 75, 100]
```

For descending order:

```python
sorted_quantities = sorted(quantities, reverse=True)

print(sorted_quantities)
```

**Output:**

```text
[100, 75, 50, 20, 10]
```

### 3.2 sort()

The `.sort()` method sorts the original list directly.

**Example:**

```python
quantities = [50, 20, 100, 10, 75]

quantities.sort()

print(quantities)
```

**Output:**

```text
[10, 20, 50, 75, 100]
```

For descending order:

```python
quantities.sort(reverse=True)

print(quantities)
```

### Difference Between sorted() and sort()

| Feature | `sorted()` | `.sort()` |
|---|---|---|
| Returns | New sorted list | None |
| Modifies original list | No | Yes |
| Works with | Any iterable | Lists only |
| Supports descending order | Yes | Yes |
| Supports custom key | Yes | Yes |

**Common mistake:**

```python
numbers = [5, 2, 8]

result = numbers.sort()

print(result)
```

Output:

```text
None
```

This happens because `.sort()` modifies the original list and does not return the sorted list.

---

## 4. Sorting Using key and lambda

The `key` parameter specifies which value Python should use when comparing elements during sorting.

A lambda function is often used to define this value.

Consider production orders:

```python
production_orders = [
    {"po_id": 101, "item_id": 201, "qty_planned": 500},
    {"po_id": 102, "item_id": 202, "qty_planned": 200},
    {"po_id": 103, "item_id": 203, "qty_planned": 800}
]
```

To sort them by planned quantity:

```python
sorted_orders = sorted(
    production_orders,
    key=lambda order: order["qty_planned"]
)

print(sorted_orders)
```

This sorts the records in ascending order of planned quantity.

For descending order:

```python
sorted_orders = sorted(
    production_orders,
    key=lambda order: order["qty_planned"],
    reverse=True
)

print(sorted_orders)
```

**Understanding the lambda function:**

```python
lambda order: order["qty_planned"]
```

- `order` represents one dictionary in the list.
- `order["qty_planned"]` retrieves the quantity.
- Python uses that value to determine the sorting order.

We are sorting the list of dictionaries based on one selected field, not sorting the dictionary itself.

**MFG-CP-03 application:**

Production orders can be arranged by planned quantity, lot records by quantity, or shipments by dispatch date.

---

## 5. Sorting Strings and Dates

Python can sort strings and date values in addition to numbers.

### Sorting strings

```python
lot_numbers = [
    "LOT003",
    "LOT001",
    "LOT002"
]

print(sorted(lot_numbers))
```

**Output:**

```text
['LOT001', 'LOT002', 'LOT003']
```

### Sorting dates

```python
from datetime import datetime

shipments = [
    {"ship_id": 501, "ship_date": datetime(2026, 12, 3)},
    {"ship_id": 502, "ship_date": datetime(2026, 11, 25)},
    {"ship_id": 503, "ship_date": datetime(2026, 12, 1)}
]

sorted_shipments = sorted(
    shipments,
    key=lambda shipment: shipment["ship_date"]
)

for shipment in sorted_shipments:
    print(shipment)
```

This arranges shipments from the oldest date to the newest date.

**MFG-CP-03 application:**

- Display shipments by dispatch date.
- Display lots by received date.
- Sort production orders by planned quantity.
- Arrange serial numbers by their identifiers.

---

## 6. Practical MFG-CP-03 Example

The following example combines Counter, defaultdict, and sorted() to process manufacturing lot information.

```python
from collections import Counter, defaultdict

lots = [
    {"lot_id": 1, "status": "RECEIVED", "quantity": 500},
    {"lot_id": 2, "status": "HOLD", "quantity": 100},
    {"lot_id": 3, "status": "RECEIVED", "quantity": 300},
    {"lot_id": 4, "status": "RELEASED", "quantity": 800},
    {"lot_id": 5, "status": "HOLD", "quantity": 200}
]

# Count lots by status.
status_summary = Counter(
    lot["status"] for lot in lots
)

print("Lot Status Summary:")
print(status_summary)

# Group lot IDs by status.
lots_by_status = defaultdict(list)

for lot in lots:
    lots_by_status[lot["status"]].append(lot["lot_id"])

print("\nLots Grouped by Status:")
print(dict(lots_by_status))

# Sort lots by quantity in descending order.
sorted_lots = sorted(
    lots,
    key=lambda lot: lot["quantity"],
    reverse=True
)

print("\nLots Sorted by Quantity:")
for lot in sorted_lots:
    print(lot)
```

This example demonstrates:

1. Counting lot statuses using Counter.
2. Grouping lot IDs using defaultdict.
3. Sorting lot records using sorted() and key.

---

## 7. Key Terms

| Term | Meaning |
|---|---|
| Collections module | Provides specialized container data types |
| Counter | Counts occurrences of elements |
| defaultdict | Provides default values for missing dictionary keys |
| OrderedDict | Dictionary with additional ordering operations |
| deque | Double-ended queue |
| namedtuple | Tuple with named fields |
| Sorting | Arranging elements in a particular order |
| `sorted()` | Returns a new sorted list |
| `.sort()` | Sorts the original list |
| `key` | Specifies the value used for sorting |
| `reverse=True` | Sorts in descending order |
| Lambda | Small anonymous function |

---

## 8. Important Points to Remember

1. The collections module provides specialized data structures that simplify data management.
2. Counter is useful for counting repeated values.
3. defaultdict avoids manually initializing missing dictionary values.
4. deque supports efficient operations at both ends of a collection.
5. namedtuple provides named access to tuple fields.
6. `sorted()` creates a new sorted list, whereas `.sort()` modifies the original list.
7. The `key` parameter allows sorting complex records using a specific field.
8. Lambda functions are useful for writing short sorting expressions.

---

## 9. Application in MFG-CP-03

The Collections Module & Sorting concepts can be applied in the Production Traceability & Lot Genealogy application in several ways:

| Concept | Possible project application |
|---|---|
| Counter | Count lots based on status |
| defaultdict | Group serial numbers by production order |
| OrderedDict | Manage specially ordered process steps |
| deque | Maintain recent manufacturing activity |
| namedtuple | Represent lightweight report records |
| sorted() | Sort lots, shipments, and production orders |
| key and lambda | Sort records based on quantity, date, or status |

These concepts will help organize manufacturing records, prepare summaries, and retrieve information in a meaningful order.

---

## 10. Revision Questions

1. What is the purpose of Python's collections module?
2. What is the difference between Counter and defaultdict?
3. What is a deque, and why is it called a double-ended queue?
4. What is the purpose of namedtuple?
5. What is the difference between sorted() and sort()?
6. What does the key parameter do during sorting?
7. How can lambda be used to sort a list of dictionaries?
8. How can Counter help summarize manufacturing lot statuses?

---

## 11. Learning Outcome

After completing this topic, I understand how Python's collections module provides specialized containers for counting, grouping, and managing data. I can distinguish between `sorted()` and `.sort()`, use custom sorting with `key` and lambda, and identify how these concepts can support lot management, production tracking, shipment records, and reporting in MFG-CP-03.

**Status:** Foundation notes prepared for S1-T19.
