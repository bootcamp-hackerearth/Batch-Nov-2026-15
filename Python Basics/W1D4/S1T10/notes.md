
# Python Notes – Loops & String Handling

## 1. Loops
- Used to execute a block of code repeatedly.
- `for` loop – Iterates over a sequence.
- `while` loop – Runs as long as the condition is True.
- `break` – Stops the loop.
- `continue` – Skips the current iteration.
- `range()` – Generates a sequence of numbers.

Example:
```python
for i in range(1, 6):
    print(i)
```

## 2. String Handling
- A string is a sequence of characters enclosed in quotes.
- Strings are immutable (cannot be changed directly).
- Indexing – Access a character using its position.
- Slicing – Extract a portion of a string.
- `len()` – Returns the length of a string.
- `upper()` – Converts to uppercase.
- `lower()` – Converts to lowercase.
- `strip()` – Removes leading and trailing spaces.
- `replace()` – Replaces a part of a string.
- `split()` – Splits a string into a list.

Example:
```python
text = "hello world"

print(text.upper())
print(text[0])
print(text[0:5])
```
