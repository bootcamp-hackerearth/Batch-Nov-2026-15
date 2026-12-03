# Python Notes – Loops & String Handling

## 1. Loops in Python

Loops are used to execute a block of code repeatedly until a condition is met or a sequence is completed.

Python supports two main types of loops:

### For Loop

- Used to iterate over a sequence such as a list, string, tuple, or range.
- Executes once for each item in the sequence.

**Syntax:**

```python
for variable in sequence:
    # statements
```

**Example:**

```python
for i in range(1, 6):
    print(i)
```

**Output:**
```text
1
2
3
4
5
```

### While Loop

- Executes a block of code as long as the condition is True.
- Useful when the number of iterations is not known in advance.

**Syntax:**

```python
while condition:
    # statements
```

**Example:**

```python
i = 1

while i <= 5:
    print(i)
    i += 1
```

### Loop Control Statements

#### Break

- Terminates the loop immediately when a condition is met.

```python
for i in range(1, 6):
    if i == 3:
        break
    print(i)
```

#### Continue

- Skips the current iteration and moves to the next iteration.

```python
for i in range(1, 6):
    if i == 3:
        continue
    print(i)
```

#### Pass

- Acts as a placeholder and does nothing.
- Useful when a statement is required syntactically but implementation is not yet added.

```python
for i in range(5):
    pass
```

### Nested Loops

- A loop inside another loop is called a nested loop.
- Commonly used for patterns, tables, and working with multidimensional data.

```python
for i in range(1, 4):
    for j in range(1, 4):
        print(i, j)
```

### Range Function

The `range()` function generates a sequence of numbers.

```python
range(start, stop, step)
```

- `start`: Starting value (default 0).
- `stop`: Ending limit (excluded).
- `step`: Increment or decrement (default 1).

Example:

```python
for i in range(2, 11, 2):
    print(i)
```

Output: `2 4 6 8 10`

---

## 2. String Handling in Python

A string is a sequence of characters enclosed within single quotes, double quotes, or triple quotes.

```python
name = "Python"
```

### String Indexing

- Each character has an index.
- Positive indexing starts from 0.
- Negative indexing starts from -1 from the end.

```python
text = "Python"

print(text[0])   # P
print(text[-1])  # n
```

### String Slicing

Used to extract a portion of a string.

**Syntax:**

```python
string[start:stop:step]
```

Example:

```python
text = "Python"

print(text[0:3])  # Pyt
print(text[2:])   # thon
print(text[::-1]) # nohtyP
```

### Common String Methods

| Method | Purpose |
|---|---|
| `upper()` | Converts to uppercase |
| `lower()` | Converts to lowercase |
| `capitalize()` | Capitalizes the first character |
| `title()` | Capitalizes each word |
| `strip()` | Removes leading and trailing whitespace |
| `replace()` | Replaces a substring |
| `split()` | Splits a string into a list |
| `join()` | Joins elements into a string |
| `find()` | Returns the index of a substring |
| `count()` | Counts occurrences of a substring |
| `startswith()` | Checks the starting characters |
| `endswith()` | Checks the ending characters |

**Example:**

```python
text = "  hello python  "

print(text.upper())
print(text.lower())
print(text.strip())
print(text.replace("python", "world"))
```

### String Immutability

- Strings in Python are immutable.
- This means their characters cannot be changed directly after creation.
- String methods generally return a new string instead of modifying the original.

```python
text = "hello"

# text[0] = "H"  # TypeError

text = "H" + text[1:]
print(text)  # Hello
```

### String Concatenation

Used to combine two or more strings using the `+` operator.

```python
first = "Hello"
second = "Python"

result = first + " " + second
print(result)
```

### String Formatting

Used to insert variables into strings.

**f-string:**

```python
name = "Arun"
age = 22

print(f"My name is {name} and I am {age} years old.")
```

---

## 3. Looping Through Strings

A string can be iterated character by character using a loop.

```python
text = "Python"

for char in text:
    print(char)
```

### Example: Count Vowels

```python
text = "programming"
count = 0

for char in text:
    if char.lower() in "aeiou":
        count += 1

print("Vowels:", count)
```

---

## 4. Common Practical Applications

- **For loops:** Processing lists, displaying records, and calculating totals.
- **While loops:** Menu-driven programs and repeated user input.
- **Break and Continue:** Controlling loop execution.
- **String indexing and slicing:** Extracting and processing text.
- **String methods:** Cleaning, validating, and formatting user input.
- **Looping through strings:** Counting characters, vowels, and checking patterns.

---

## 5. Key Points to Remember

- Use `for` when iterating over a sequence.
- Use `while` when repetition depends on a condition.
- Use `break` to exit a loop.
- Use `continue` to skip an iteration.
- Use `pass` as a placeholder.
- Python strings are immutable.
- String indexing starts from 0.
- Negative indexing starts from the end.
- Slicing uses `[start:stop:step]`.
- String methods help manipulate and process text.