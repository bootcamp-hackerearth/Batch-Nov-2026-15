# Collections Module & Sorting

The `collections` module provides specialized container data types that extend the functionality of Python's built-in collections. Sorting helps arrange data in ascending or descending order for easier processing and analysis.

---

## Key Terms

- collections module
- Counter
- defaultdict
- namedtuple
- deque
- sort()
- sorted()
- key
- reverse
- lambda

---

## 1. Counter

### What is it?
Counts the frequency of elements in a collection.

### Why use it?
Used to quickly count repeated values without manually tracking occurrences.

### Example

```python
from collections import Counter

lots = ["LOT001", "LOT002", "LOT001", "LOT003"]

count = Counter(lots)

print(count)
```

### Real-world Use Case
Counting how many times each lot number appears in transaction records.

---

## 2. defaultdict

### What is it?
A dictionary that provides a default value for missing keys.

### Why use it?
Avoids KeyError and simplifies grouping data.

### Example

```python
from collections import defaultdict

inventory = defaultdict(int)

inventory["Bolt"] += 1
inventory["Bolt"] += 1

print(inventory)
```

### Real-world Use Case
Tracking item quantities in inventory.

---

## 3. namedtuple

### What is it?
A tuple with named fields.

### Why use it?
Makes code more readable than using numeric indexes.

### Example

```python
from collections import namedtuple

Lot = namedtuple("Lot", ["lot_id", "quantity"])

lot = Lot("LOT001", 100)

print(lot.lot_id)
```

### Real-world Use Case
Representing lot details in a structured format.

---

## 4. deque

### What is it?
A double-ended queue optimized for adding and removing elements.

### Why use it?
Faster than lists for queue operations.

### Example

```python
from collections import deque

shipments = deque()

shipments.append("LOT001")
shipments.append("LOT002")

print(shipments)
```

### Real-world Use Case
Managing shipment processing queues.

---

## 5. Sorting

### What is it?
Arranging data in ascending or descending order.

### Why use it?
Makes data easier to search, analyze, and display.

---

### sort()

Sorts the original list.

```python
lots = ["LOT003", "LOT001", "LOT002"]

lots.sort()

print(lots)
```

---

### sorted()

Returns a new sorted list without modifying the original.

```python
lots = ["LOT003", "LOT001", "LOT002"]

sorted_lots = sorted(lots)

print(sorted_lots)
```

---

### Descending Order

```python
lots.sort(reverse=True)

print(lots)
```

---

### Sorting with Key

```python
items = [
    {"name": "Bolt", "qty": 50},
    {"name": "Nut", "qty": 20}
]

items.sort(key=lambda item: item["qty"])

print(items)
```

### Real-world Use Case
Sorting inventory items by quantity or sorting lots by creation date.

---