# SQL JOINs

## What is a JOIN?
A JOIN is used to combine data from two or more tables using a common column.

## Types of JOINs

### INNER JOIN
Returns only matching records from both tables.

```sql
SELECT * FROM lots l
INNER JOIN shipments s
ON l.lot_id = s.lot_id;
```

### LEFT JOIN
Returns all records from the left table and matching records from the right table.

```sql
SELECT * FROM lots l
LEFT JOIN shipments s
ON l.lot_id = s.lot_id;
```

### RIGHT JOIN
Returns all records from the right table and matching records from the left table.

### FULL OUTER JOIN
Returns all records from both tables, matched or unmatched.

### SELF JOIN
A table joins with itself.

## Project Relevance

- Link lots with shipments.
- Track parent-child lot genealogy.
- Trace production consumption.
- Support recall and traceability reports.

## Key Syntax

```sql
SELECT columns
FROM table1
JOIN table2
ON table1.column = table2.column;
```