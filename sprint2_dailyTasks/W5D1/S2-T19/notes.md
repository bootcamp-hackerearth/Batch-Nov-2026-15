# SQL JOINs – Personal Notes

## 1. What is a JOIN?

- A JOIN combines rows from two or more tables.
- It connects tables using a related column.
- Usually, we connect a Primary Key (PK) with a Foreign Key (FK).

**Example:**
- `books` table contains book details.
- `authors` table contains author details.
- Both tables can be connected using `author_id`.

## 2. Types of JOINs

### A. INNER JOIN
- Returns only matching records from both tables.
- If there is no match, the row is excluded.

```sql
SELECT books.title, authors.author_name
FROM books
INNER JOIN authors
ON books.author_id = authors.author_id;
```

**Remember:** Only matching rows.

### B. LEFT JOIN (LEFT OUTER JOIN)
- Returns all records from the left table.
- Matching records from the right table are included.
- If no match exists, right-table columns contain NULL.

```sql
SELECT books.title, authors.author_name
FROM books
LEFT JOIN authors
ON books.author_id = authors.author_id;
```

**Remember:** Everything from the left table.

### C. RIGHT JOIN (RIGHT OUTER JOIN)
- Returns all records from the right table.
- Matching records from the left table are included.
- Unmatched left-side columns contain NULL.

```sql
SELECT books.title, authors.author_name
FROM books
RIGHT JOIN authors