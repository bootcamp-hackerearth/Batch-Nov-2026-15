# Python Collections: Lists, Tuples, Sets & Dictionaries

## Quick Comparison

| Feature   | List         | Tuple        | Set            | Dictionary        |
|-----------|--------------|--------------|----------------|-------------------|
| Syntax    | `[1, 2, 3]`  | `(1, 2, 3)`  | `{1, 2, 3}`    | `{"a": 1, "b": 2}`|
| Ordered   | Yes          | Yes          | No             | Yes (3.7+)        |
| Mutable   | Yes          | No           | Yes            | Yes               |
| Duplicates| Allowed      | Allowed      | Not allowed    | Keys must be unique|
| Indexing  | Yes          | Yes          | No             | By key            |

---

## 1. List
An ordered, changeable collection.

```python
fruits = ["apple", "banana", "cherry"]
fruits.append("mango")      # add at end
fruits.insert(1, "kiwi")    # add at index
fruits.remove("banana")     # remove by value
fruits.pop()                # remove last item
fruits.sort()               # sort in place
print(fruits[0])            # indexing
print(fruits[1:3])          # slicing
```

**Use when:** you need an ordered collection that changes.

---

## 2. Tuple
An ordered, **unchangeable** collection.

```python
point = (10, 20)
x, y = point                # unpacking
print(point[0])
single = (5,)               # single-item tuple needs a comma
```

**Use when:** data should not change (coordinates, fixed records).

---

## 3. Set
An unordered collection of **unique** items.

```python
nums = {1, 2, 3, 3}         # -> {1, 2, 3}
nums.add(4)
nums.discard(2)
a = {1, 2, 3}
b = {3, 4, 5}
print(a | b)                # union
print(a & b)                # intersection
print(a - b)                # difference
```

**Use when:** removing duplicates or checking membership quickly.

---

## 4. Dictionary
Stores data as **key-value pairs**.

```python
student = {"name": "Ravi", "age": 22}
student["city"] = "Kochi"           # add / update
print(student.get("name"))          # safe access
del student["age"]                  # delete
for key, value in student.items():
    print(key, value)
print(student.keys())
print(student.values())
```

**Use when:** you need fast lookup by a name or key.

---

## Handy Tips
- Remove duplicates from a list: `list(set(my_list))`
- Check if item exists: `"apple" in fruits`
- Length of any collection: `len(x)`
- Empty set is `set()`, not `{}` (that creates an empty dict)
- Comprehensions work too: `[x*2 for x in range(5)]`

## Common Mistakes
- Trying to change a tuple (raises `TypeError`)
- Expecting a set to keep order or hold duplicates
- Using `dict["key"]` on a missing key (raises `KeyError`, so use `.get()`)
- Using a list as a dictionary key (keys must be immutable)

## Revision Checklist
- [ ] Know the difference between all four
- [ ] Can add, remove, and update items
- [ ] Can loop through each one
- [ ] Understand when to use which