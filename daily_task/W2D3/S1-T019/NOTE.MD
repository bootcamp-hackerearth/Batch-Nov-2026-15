# Python Collections Module & Sorting

## Part 1: Collections Module

```python
from collections import Counter, defaultdict, deque, namedtuple, OrderedDict
```

| Tool          | What it does                                  | Use when                          |
|---------------|-----------------------------------------------|-----------------------------------|
| `Counter`     | Counts items                                  | Word or letter frequency          |
| `defaultdict` | Dict with a default value for missing keys    | Grouping items, avoiding KeyError |
| `deque`       | Fast add/remove at both ends                  | Queues, recent-items history      |
| `namedtuple`  | Tuple with named fields                       | Lightweight records               |
| `OrderedDict` | Dict that remembers order (and can reorder)   | Rarely needed since 3.7           |

### Counter
```python
words = ["apple", "banana", "apple", "cherry", "apple"]
count = Counter(words)
print(count)                    # Counter({'apple': 3, 'banana': 1, 'cherry': 1})
print(count["apple"])           # 3
print(count.most_common(2))     # [('apple', 3), ('banana', 1)]
```

### defaultdict
```python
groups = defaultdict(list)      # missing key -> empty list
groups["fruits"].append("apple")
groups["fruits"].append("mango")
print(groups)                   # {'fruits': ['apple', 'mango']}

total = defaultdict(int)        # missing key -> 0
total["a"] += 5
```

### deque
```python
q = deque([1, 2, 3])
q.append(4)                     # add right
q.appendleft(0)                 # add left
q.pop()                         # remove right
q.popleft()                     # remove left
q.rotate(1)                     # rotate items
```

### namedtuple
```python
Student = namedtuple("Student", ["name", "age"])
s = Student("Ravi", 22)
print(s.name, s.age)            # access by name
print(s[0])                     # or by index
```

---

## Part 2: Sorting

### sorted() vs .sort()

| Feature        | `sorted(x)`            | `x.sort()`              |
|----------------|------------------------|-------------------------|
| Returns        | New sorted list        | `None` (changes in place)|
| Original list  | Unchanged              | Changed                 |
| Works on       | Any iterable           | Lists only              |

```python
nums = [5, 2, 9, 1]
print(sorted(nums))                 # [1, 2, 5, 9]
print(sorted(nums, reverse=True))   # [9, 5, 2, 1]
nums.sort()                         # nums is now sorted
```

### Sorting with `key`
```python
words = ["banana", "kiwi", "apple"]
print(sorted(words, key=len))               # by length
print(sorted(words, key=str.lower))         # case-insensitive
```

### Sorting a list of dicts
```python
students = [
    {"name": "Ravi", "marks": 80},
    {"name": "Anu", "marks": 95},
    {"name": "Sam", "marks": 70},
]

# using lambda
print(sorted(students, key=lambda s: s["marks"], reverse=True))

# using itemgetter
from operator import itemgetter
print(sorted(students, key=itemgetter("marks")))
```

### Sorting by multiple fields
```python
# marks high to low, then name A to Z
sorted(students, key=lambda s: (-s["marks"], s["name"]))
```

### Sorting a dictionary
```python
scores = {"a": 3, "b": 1, "c": 2}
print(sorted(scores))                           # keys: ['a', 'b', 'c']
print(sorted(scores.items(), key=lambda x: x[1]))   # by value
print(dict(sorted(scores.items(), key=lambda x: x[1])))
```

---

## Handy Tips
- Sorting is **stable**: equal items keep their original order
- `sorted()` always returns a list
- Use `-value` in the key to sort numbers in descending order within a multi-field sort
- `Counter` supports math: `Counter("aab") + Counter("abc")`

## Common Mistakes
- Writing `nums = nums.sort()` (this sets `nums` to `None`)
- Sorting a list with mixed types (e.g. ints and strings) raises `TypeError`
- Forgetting that `sorted(dict)` returns only the keys
- Calling `lambda` with `()` inside `key` (use `key=len`, not `key=len()`)
