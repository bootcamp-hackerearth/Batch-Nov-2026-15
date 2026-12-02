# W1D4 [Week 1, Day 4] — Loops & Strings Revision Notes (`S1-T10` [Sprint 1, Task 10])

## 1. `for` Loops & Helpers
- **`for item in sequence`:** Repeats over every character in a string or item in a list.
- **`range(start, stop, step)`:** Generates a sequence of numbers (for example, `range(1, 6)` gives `1` to `5`).
- **`enumerate(items, start=1)`:** Gives both index number and value at the same time.
- **`zip(list_a, list_b)`:** Pairs items from two lists side by side (like `lot_names` and `quantities`).

## 2. `while` Loops & Loop Controls
- **`while condition`:** Keeps running until a condition turns `False` (useful for scanning batches until stock hits `0` or scanning trace links).
- **`break`:** Exits the loop immediately when a target or hold error is found.
- **`continue`:** Skips the current item and moves to the next iteration.
- **`pass`:** Empty placeholder when no action is needed yet.
- **`else` on loops:** Runs only if the loop finished normally without hitting `break`.

## 3. String Operations & Methods
- **Immutability:** Strings cannot be changed in place; methods return a new string.
- **Slicing & Indexing:** `serial[0]` gets the first character, `serial[-1]` gets the last character, `serial.split("-")` breaks text into parts.
- **Common Methods:** `.strip()`, `.upper()`, `.lower()`, `.replace()`, `.startswith()`, `.endswith()`, `.isdigit()`, `"-".join(parts)`.
- **Project Connection (`MFG-CP-03` [Capstone Project #03]):** `F-02` [Feature 02: Finished Goods Serialization] and `R-08` [Rule 08: Serial Format] use string splitting and a `for` loop over digits to verify the modulo-10 check digit.