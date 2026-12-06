# W1D5 [Week 1, Day 5] — Functions & Comprehensions Notes (`S1-T13` [Sprint 1, Task 13])

## 1. Functions (`def`) & Arguments
- **Function (`def`):** A reusable block of code that takes inputs (parameters) and sends back a result using `return`.
- **Default & Keyword Arguments:** Give parameters fallback values (`def greet(name="User"):`) or pass them by name (`greet(name="Rajnish")`).
- **`*args` & `**kwargs`:** `*args` collects extra positional values into a `tuple`; `**kwargs` collects extra `key=value` pairs into a `dict`.
- **`lambda`:** A short one-line anonymous function (`square = lambda x: x * x`).

## 2. Variable Scope (`LEGB` [Local, Enclosing, Global, Built-in])
- **Local:** Variables created inside a function (exist only inside that function).
- **Enclosing:** Variables in an outer function when one function is nested inside another (`nonlocal` modifies them).
- **Global:** Variables created at the top level of a file (`global` lets a function modify them).
- **Built-in:** Python's built-in names like `len`, `sum`, `print`.

## 3. Comprehensions (Short One-Line Loops)
- **List Comprehension:** `[x * 2 for x in nums if x > 0]` builds a new `list` in one line.
- **Dict Comprehension:** `{k: v for k, v in pairs}` builds a new `dict` in one line.
- **Set Comprehension:** `{x for x in items}` builds a unique `set` in one line.
- **Project Connection (`MFG-CP-03` [Capstone Project #03]):** Functions wrap `F-01` [Feature 01: Lot Creation] and `F-08` [Feature 08: Hold/Release], while comprehensions filter active vs. held lots quickly.