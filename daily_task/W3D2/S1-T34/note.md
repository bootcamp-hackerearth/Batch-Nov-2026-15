# Python Dunder (Magic) Methods

## Part 1: Core Ideas

**Dunder** = "double underscore", like `__init__`. These are special methods that Python calls automatically when you use built-in syntax or functions on your objects.

| You write        | Python calls                |
|------------------|-----------------------------|
| `Book("A")`      | `__init__`                  |
| `print(obj)`     | `__str__`                   |
| `a + b`          | `a.__add__(b)`              |
| `len(obj)`       | `obj.__len__()`             |
| `obj[0]`         | `obj.__getitem__(0)`        |
| `a == b`         | `a.__eq__(b)`               |

You rarely call dunder methods directly. Write `len(x)`, not `x.__len__()`.

---

## Part 2: Object Creation and Display

```python
class Book:
    def __init__(self, title, pages):
        self.title = title
        self.pages = pages

    def __str__(self):                    # friendly, for users
        return f"{self.title} ({self.pages} pages)"

    def __repr__(self):                   # exact, for developers
        return f"Book({self.title!r}, {self.pages})"

b = Book("Python Basics", 300)
print(b)                                  # Python Basics (300 pages)
print(repr(b))                            # Book('Python Basics', 300)
print([b])                                # lists use __repr__
```

| Method     | Used by                     | Goal                          |
|------------|-----------------------------|-------------------------------|
| `__str__`  | `print()`, `str()`          | Readable                      |
| `__repr__` | `repr()`, debugger, lists   | Unambiguous (ideally re-creatable) |

If only one is defined, define `__repr__`. Python falls back to it when `__str__` is missing.

---

## Part 3: Operator Overloading

```python
class Vector:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __add__(self, other):             # v1 + v2
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other):             # v1 - v2
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, n):                 # v * 3
        return Vector(self.x * n, self.y * n)

    def __rmul__(self, n):                # 3 * v
        return self * n

    def __repr__(self):
        return f"Vector({self.x}, {self.y})"

print(Vector(1, 2) + Vector(3, 4))        # Vector(4, 6)
print(Vector(1, 2) * 3)                   # Vector(3, 6)
print(3 * Vector(1, 2))                   # Vector(3, 6)
```

| Operator | Method        | Reversed (left side not your class) |
|----------|---------------|-------------------------------------|
| `+`      | `__add__`     | `__radd__`                          |
| `-`      | `__sub__`     | `__rsub__`                          |
| `*`      | `__mul__`     | `__rmul__`                          |
| `/`      | `__truediv__` | `__rtruediv__`                      |
| `//`     | `__floordiv__`| `__rfloordiv__`                     |
| `%`      | `__mod__`     | `__rmod__`                          |
| `**`     | `__pow__`     | `__rpow__`                          |

---

## Part 4: Comparison Methods

```python
class Student:
    def __init__(self, name, marks):
        self.name, self.marks = name, marks

    def __eq__(self, other):              # ==
        return self.marks == other.marks

    def __lt__(self, other):              # <
        return self.marks < other.marks

    def __repr__(self):
        return f"Student({self.name!r}, {self.marks})"

students = [Student("Ravi", 80), Student("Anu", 95), Student("Sam", 70)]
print(sorted(students))                   # works because of __lt__
print(max(students))
```

| Operator | Method   |
|----------|----------|
| `==`     | `__eq__` |
| `!=`     | `__ne__` |
| `<`      | `__lt__` |
| `<=`     | `__le__` |
| `>`      | `__gt__` |
| `>=`     | `__ge__` |

Shortcut: define `__eq__` and `__lt__`, then add `@functools.total_ordering` to get the rest.

**Important:** defining `__eq__` without `__hash__` makes objects unhashable (unusable in sets or as dict keys).

---

## Part 5: Container Methods

```python
class Playlist:
    def __init__(self):
        self.songs = []

    def add(self, song):
        self.songs.append(song)

    def __len__(self):                    # len(p)
        return len(self.songs)

    def __getitem__(self, index):         # p[0], slicing, and for-loops
        return self.songs[index]

    def __setitem__(self, index, value):  # p[0] = "new"
        self.songs[index] = value

    def __delitem__(self, index):         # del p[0]
        del self.songs[index]

    def __contains__(self, song):         # "x" in p
        return song in self.songs

p = Playlist()
p.add("Song A")
p.add("Song B")
print(len(p), p[0], "Song B" in p)
for s in p:                               # works via __getitem__
    print(s)
```

---

## Part 6: Iteration

```python
class Countdown:
    def __init__(self, start):
        self.start = start

    def __iter__(self):                   # returns an iterator
        n = self.start
        while n > 0:
            yield n                       # generator makes this easy
            n -= 1

print(list(Countdown(3)))                 # [3, 2, 1]
```

| Method     | Purpose                                    |
|------------|--------------------------------------------|
| `__iter__` | Returns an iterator for `for` loops        |
| `__next__` | Returns the next item (raise `StopIteration` at the end) |

---

## Part 7: Other Useful Dunders

```python
class Counter:
    def __init__(self):
        self.count = 0

    def __call__(self):                   # obj() makes the object callable
        self.count += 1
        return self.count

    def __bool__(self):                   # if obj:
        return self.count > 0

c = Counter()
print(bool(c))                            # False
c(); c()
print(c.count, bool(c))                   # 2 True
```

### Context manager (`with` statement)
```python
class Timer:
    def __enter__(self):
        import time
        self.start = time.time()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        import time
        print(f"Took {time.time() - self.start:.2f}s")
        return False                      # False = don't hide exceptions

with Timer():
    sum(range(1_000_000))
```

### Quick list
| Method          | Triggered by                  |
|-----------------|-------------------------------|
| `__init__`      | Creating an object            |
| `__del__`       | Object being destroyed (avoid relying on it) |
| `__call__`      | `obj()`                       |
| `__bool__`      | `if obj:`                     |
| `__hash__`      | `hash(obj)`, sets, dict keys  |
| `__enter__`, `__exit__` | `with obj:`           |
| `__getattr__`   | Accessing a missing attribute |
| `__format__`    | `f"{obj:spec}"`               |

---
