# Python – Collections Module & Sorting

## 1. Collections Module
- A built-in Python module that provides specialised container datatypes.
- Helps store and manage data efficiently.

### Important Collections

**1. Counter**
- Counts the frequency of elements.
- Useful for finding repeated items.

```python
from collections import Counter

items = ['A', 'B', 'A', 'C', 'A']
print(Counter(items))
```

**2. defaultdict**
- Provides a default value when a key doesn't exist.
- Avoids KeyError.

```python
from collections import defaultdict

data = defaultdict(int)
data['apple'] += 1
print(data)
```

**3. deque**
- Double-ended queue.
- Allows fast insertion and deletion from both ends.

```python
from collections import deque

q = deque([10, 20, 30])
q.append(40)
q.appendleft(5)
q.pop()
q.popleft()
```

**4. namedtuple**
- Creates tuple-like objects with named fields.
- Makes data easier to access and understand.

```python
from collections import namedtuple

Student = namedtuple('Student', ['name', 'age'])
s = Student('Ram', 21)
print(s.name)
```

---

## 2. Sorting in Python

Sorting means arranging elements in ascending or descending order.

### sorted()
- Returns a new sorted list.
- Does not modify the original collection.

```python
numbers = [5, 2, 8, 1]
print(sorted(numbers))
print(sorted(numbers, reverse=True))
```

### sort()
- Sorts a list in place.
- Modifies the original list.
- Does not return a new sorted list.

```python
numbers = [5, 2, 8, 1]
numbers.sort()
print(numbers)
```

### Sorting with key
- `key` specifies the value used for comparison.
- Useful when sorting strings, dictionaries or objects.

```python
names = ['Ram', 'Alexander', 'Sam']
print(sorted(names, key=len))
```

### Lambda with Sorting
- Lambda is a small anonymous function.
- Useful for custom sorting.

```python
students = [('Ram', 80), ('Sam', 95), ('Raj', 70)]

students.sort(key=lambda x: x[1])
print(students)
```

### Important Difference

| `sort()` | `sorted()` |
|---|---|
| Modifies original list | Returns a new list |
| Works on lists | Works on any iterable |
| Returns None | Returns sorted list |

---

## Quick Revision
- `Counter` → Frequency counting
- `defaultdict` → Default values for missing keys
- `deque` → Insertion and deletion at both ends
- `namedtuple` → Named tuple fields
- `sort()` → In-place sorting
- `sorted()` → New sorted list
- `key` → Custom sorting criteria
- `reverse=True` → Descending order