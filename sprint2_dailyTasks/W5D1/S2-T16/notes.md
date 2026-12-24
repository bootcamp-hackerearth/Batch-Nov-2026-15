# SQL Aggregates & Grouping – Notes

## 1. Aggregate Functions

Aggregate functions perform calculations on multiple rows and return a single value.

| Function | Purpose |
|---|---|
| `COUNT()` | Counts the number of rows |
| `SUM()` | Calculates the total |
| `AVG()` | Calculates the average |
| `MIN()` | Finds the minimum value |
| `MAX()` | Finds the maximum value |

### Examples

```sql
-- Count total books
SELECT COUNT(*) FROM books;

-- Find average book price
SELECT AVG(price) FROM books;

-- Find the highest book price
SELECT MAX(price) FROM books;

-- Find the lowest book price
SELECT MIN(price) FROM books;

-- Calculate total book price
SELECT SUM(price) FROM books;
```

## 2. GROUP BY

- `GROUP BY` groups rows having the same values.
- It is commonly used with aggregate functions.
- It returns one result for each group.

### Example

Find the number of books in each category.

```sql
SELECT category, COUNT(*)
FROM books
GROUP BY category;
```

## 3. HAVING Clause

- `HAVING` filters grouped results.
- It is generally used with aggregate functions.
- Unlike `WHERE`, it filters groups rather than individual rows.

### Example

Display categories having more than 2 books.

```sql
SELECT category, COUNT(*)
FROM books
GROUP BY category
HAVING COUNT(*) > 2;
```

## 4. WHERE vs HAVING

| WHERE | HAVING |
|---|---|
| Filters individual rows | Filters groups |
| Applied before grouping | Applied after grouping |
| Cannot normally filter using aggregate results | Can filter using aggregate results |

### Example

```sql
SELECT category, AVG(price)
FROM books
WHERE price > 200
GROUP BY category
HAVING AVG(price) > 300;
```

## 5. ORDER BY with GROUP BY

`ORDER BY` sorts the grouped results.

```sql
SELECT category, COUNT(*) AS total_books
FROM books
GROUP BY category
ORDER BY total_books DESC;
```

## 6. Important Points

- `COUNT(*)` counts all rows.
- `COUNT(column)` ignores NULL values.
- Aggregate functions generally ignore NULL values.
- `GROUP BY` can contain multiple columns.
- `WHERE` is applied before `GROUP BY`.
- `HAVING` is applied after `GROUP BY`.
- `ORDER BY` sorts the final result.

## 7. SQL Execution Order

Remember this basic logical execution order:

1. FROM
2. WHERE
3. GROUP BY
4. HAVING
5. SELECT
6. ORDER BY
7. LIMIT

---

**Key takeaway:** Aggregate functions calculate values, GROUP BY creates groups, HAVING filters groups, and ORDER BY sorts the results.