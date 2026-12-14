# SQL Aggregates & Grouping

SQL Aggregate Functions are used to perform calculations on multiple rows and return a single result. They are commonly used for reporting, analysis, and summarizing data.

## Aggregate Functions

### COUNT()
Counts the number of rows.

```sql
SELECT COUNT(*) FROM lots;
```

Example: Find the total number of lots.

### SUM()
Calculates the total of numeric values.

```sql
SELECT SUM(qty) FROM lots;
```

Example: Find the total inventory quantity.

### AVG()
Returns the average value.

```sql
SELECT AVG(qty) FROM lots;
```

Example: Find the average quantity per lot.

### MIN()
Returns the smallest value.

```sql
SELECT MIN(qty) FROM lots;
```

Example: Find the minimum lot quantity.

### MAX()
Returns the largest value.

```sql
SELECT MAX(qty) FROM lots;
```

Example: Find the maximum lot quantity.

---

## GROUP BY

`GROUP BY` groups rows with the same values into summary rows.

Syntax:

```sql
SELECT column_name, aggregate_function(column_name)
FROM table_name
GROUP BY column_name;
```

Example:

```sql
SELECT supplier_id, COUNT(*)
FROM lots
GROUP BY supplier_id;
```

This shows the number of lots supplied by each supplier.

---

## HAVING

`HAVING` filters grouped results after grouping is performed.

Example:

```sql
SELECT supplier_id, COUNT(*)
FROM lots
GROUP BY supplier_id
HAVING COUNT(*) > 2;
```

This displays suppliers with more than two lots.

---

## WHERE vs HAVING

- `WHERE` filters rows before grouping.
- `HAVING` filters groups after grouping.
- `WHERE` cannot use aggregate functions.
- `HAVING` can use aggregate functions.

Example:

```sql
SELECT supplier_id, COUNT(*)
FROM lots
WHERE status = 'available'
GROUP BY supplier_id
HAVING COUNT(*) > 1;
```

---