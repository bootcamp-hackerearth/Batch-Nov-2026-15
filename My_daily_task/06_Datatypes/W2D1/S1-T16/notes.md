# Lists, Tuples, Sets & Dictionaries
---

## 1. Lists

### What is it?
A list is an ordered and mutable collection of items.

### Why use it?
- Store multiple related values.
- Add, remove, and modify elements.
- Maintain insertion order.

### Example
```python
fruits = ["apple", "banana", "mango"]

fruits.append("orange")
fruits[1] = "grapes"
```

### Common Operations
- append()
- insert()
- remove()
- pop()
- sort()
- len()

### Real-world Use Case
Shopping cart items in an e-commerce application.

---

## 2. Tuples

### What is it?
A tuple is an ordered and immutable collection of items.

### Why use it?
- Protect data from accidental modification.
- Store fixed values.
- Faster than lists for read-only data.

### Example
```python
coordinates = (10, 20)

print(coordinates[0])
```

### Common Operations
- Indexing
- Slicing
- count()
- index()

### Real-world Use Case
GPS coordinates (latitude, longitude).

---

## 3. Sets

### What is it?
A set is an unordered collection of unique elements.

### Why use it?
- Remove duplicates.
- Perform mathematical set operations.
- Fast membership testing.

### Example
```python
numbers = {1, 2, 3, 3, 4}

print(numbers)
```

Output:
```python
{1, 2, 3, 4}
```

### Common Operations
- add()
- remove()
- union()
- intersection()
- difference()

### Real-world Use Case
Tracking unique website visitors.

---

## 4. Dictionaries

### What is it?
A dictionary stores data as key-value pairs.

### Why use it?
- Quick data lookup using keys.
- Organize structured information.
- Easy updates and retrieval.

### Example
```python
student = {
    "name": "Vethavarshini",
    "age": 21
}

print(student["name"])
```

### Common Operations
- keys()
- values()
- items()
- get()
- update()

### Real-world Use Case
Employee records using employee ID as the key.

---

## Comparison

| Feature | List | Tuple | Set | Dictionary |
|----------|------|--------|------|------------|
| Ordered | Yes | Yes | No | Yes |
| Mutable | Yes | No | Yes | Yes |
| Duplicates Allowed | Yes | Yes | No | Keys: No |
| Index Access | Yes | Yes | No | By Key |

---