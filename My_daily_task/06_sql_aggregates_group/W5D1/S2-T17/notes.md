![alt text](image.png)

#  SQL Aggregate Functions, GROUP BY, HAVING and CASE

### 1. Aggregate Functions
Aggregate functions perform calculations on multiple rows and return a single result.

- `COUNT()` – Counts records.
- `SUM()` – Calculates the total.
- `AVG()` – Calculates the average.
- `MIN()` – Finds the minimum value.
- `MAX()` – Finds the maximum value.

### 2. GROUP BY
- Groups rows having the same values.
- Used with aggregate functions.
- Example: Grouping books by author.

### 3. HAVING
- Filters grouped records.
- Used with `GROUP BY`.
- Example: Finding authors who have more than one book.

### 4. CASE Statement
- Used to apply conditional logic in SQL.
- Returns different values based on conditions.
- Classified loans into:
  - Returned
  - On time
  - Overdue

### 5. Loan Statistics
Calculated:
- Total number of books.
- Total number of members.
- Total, returned and active loans.
- Average loans per borrowing member.
- Loans grouped by status.