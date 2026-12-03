# Collections Module & Sorting

### 1. Count Characters with Counter
Created a program using `Counter` to count the occurrence of each character in a string.

- Imported and used `Counter` from the `collections` module.
- Automatically counted character frequencies.
- Avoided manually tracking counts using loops.

![alt text](screenshots/count.png)

---

### 2. Group Records with defaultdict(list)
Created a program to group lot records by category using `defaultdict(list)`.

- Used `defaultdict(list)` to create lists automatically for new keys.
- Grouped related records without checking if keys already exist.
- Simplified dictionary handling.

![alt text](screenshots/record.png)
---

### 3. Word Frequency Counter
Created a program that:
- Read data from a text file.
- Split text into words.
- Counted word frequencies using `Counter`.
- Displayed the top 10 most common words.

- Read data from files using `open()`.
- Processed text using `split()`.
- Combined file handling with the collections module.
- Used `most_common()` to find frequently occurring words.

![alt text](screenshots/freq.png)
---

### 4. Leaderboard using namedtuple and sorted()
Created a leaderboard of students and scores using `namedtuple` and `sorted()`.

- Used `namedtuple` to create simple structured records.
- Sorted records using `sorted()`.
- Applied `lambda` as a sorting key.
- Displayed records in descending order of score.

![alt text](screenshots/leader.png)
---

## Key Concepts Learned

### Counter
- Counts occurrences of items.
- Useful for character counting and word-frequency analysis.

### defaultdict
- Automatically creates default values for missing keys.
- Useful for grouping related data.

### namedtuple
- Provides named fields instead of numeric indexes.
- Improves code readability.

### Sorting
- `sorted()` returns a new sorted list.
- `reverse=True` sorts in descending order.
- `key=` allows custom sorting logic.

---