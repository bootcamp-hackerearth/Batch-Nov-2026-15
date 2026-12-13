# Assignment 1 – INSERT and SELECT Basics

Learned how to insert records into MySQL tables and retrieve data using different SELECT queries.

## 2. Database Used
- Database: `library_practice`
- Tables: `authors`, `books`, `books_shortlist`

## 3. Topics Covered

![alt text](screenshots/image.png)

### A. INSERT – Single Row
Inserted authors individually into the `authors` table.

```sql
INSERT INTO authors (name, country)
VALUES ('J.K. Rowling', 'United Kingdom');
```

Repeated the INSERT statement for George Orwell and Robert Kiyosaki.

Used `WHERE NOT EXISTS` to avoid inserting authors who were already present.

### B. Multi-Row INSERT
Inserted five books using a single INSERT statement.

```sql
INSERT INTO books (title, published_year, isbn, author_id)
VALUES
('Harry Potter and the Chamber of Secrets', 2023, 'ISBN1001', 2),
('Animal Farm', 1945, 'ISBN1002', 4),
('Rich Dad Poor Dad', 2021, 'ISBN1003', 5),
('1984', 1949, 'ISBN1004', 4),
('Harry Potter and the Prisoner of Azkaban', 2022, 'ISBN1005', 2);
```

Each book references an existing author using `author_id`.

### C. SELECT – Explicit Column Names
Retrieved book records by specifying column names instead of using `SELECT *`.

```sql
SELECT id, title, published_year, isbn, author_id
FROM books;
```

### D. Computed Column and Alias
Used `CASE` to check whether a book was published after 2020.

```sql
SELECT
    title,
    published_year,
    CASE
        WHEN published_year > 2020 THEN 'Yes'
        ELSE 'No'
    END AS is_recent
FROM books;
```

`is_recent` is an alias for the computed column.

### E. DISTINCT
Used DISTINCT to retrieve unique author IDs from the books table.

```sql
SELECT DISTINCT author_id
FROM books;
```

This removes duplicate author IDs from the result.

### F. CREATE TABLE LIKE
Created `books_shortlist` using the same table structure as `books`.

```sql
CREATE TABLE books_shortlist LIKE books;
```

### G. INSERT INTO SELECT
Copied books published after 2020 into `books_shortlist`.

```sql
INSERT INTO books_shortlist
(title, published_year, isbn, author_id, status, publisher)
SELECT
    title,
    published_year,
    isbn,
    author_id,
    status,
    publisher
FROM books
WHERE published_year > 2020;
```

# Assignment 2 – WHERE: Filtering Precisely

Learned how to filter records from a MySQL table using different WHERE conditions.

## 2. Topics Covered

- **Comparison:** Used `>` to retrieve books published after 2015.
- **BETWEEN:** Filtered books within a specific year range.
- **IN:** Retrieved books belonging to specific author IDs.
- **LIKE:** Used `LIKE 'H%'` to find titles starting with H.
- **IS NULL:** Retrieved books with missing publisher values.
- **AND / OR:** Combined multiple conditions using parentheses.

## 3. NULL Comparison

- `WHERE publisher = NULL` – Returns 0 rows.
- `WHERE publisher IS NULL` – Correctly retrieves NULL values.

![alt text](screenshots/image-1.png)


# Assignment 3 – ORDER BY, LIMIT and OFFSET

- Used `ORDER BY` to sort books by published year in descending order.
- Used a secondary sort with title in ascending order.
- Practised pagination using `LIMIT` and `OFFSET`.
- Combined `WHERE`, `ORDER BY`, and `LIMIT` to filter, sort, and retrieve records.


### ORDER BY
Sorts records in ascending or descending order.
- `ASC` – Ascending order.
- `DESC` – Descending order.

### LIMIT
Specifies the maximum number of rows to retrieve.

### OFFSET
Specifies how many rows to skip before retrieving records.

**Pagination Formula:**

`OFFSET = (Page Number - 1) * Records Per Page`

Example: For 2 records per page:
- Page 1: `LIMIT 2 OFFSET 0`
- Page 2: `LIMIT 2 OFFSET 2`
- Page 3: `LIMIT 2 OFFSET 4`

## What I Practised
- Sorted books by `published_year DESC, title ASC`.
- Retrieved records page by page using `LIMIT` and `OFFSET`.
- Filtered books published after 2015.
- Sorted filtered records by published year and retrieved the first 3 records.

![alt text](screenshots/image-2.png)


# Assignment 4 – UPDATE and DELETE Safely

- Practised updating single and multiple columns.
- Performed batch updates using `WHERE`.
- Followed the SELECT-before-UPDATE safety habit.
- Tested unsafe UPDATE using `WHERE 1=1` on a practice copy.
- Practised DELETE using SELECT-before-DELETE.
- Understood foreign key constraints and `ON DELETE RESTRICT`.

## Task 1 – UPDATE
- Completed single-row, multi-column, and batch updates.
- Verified changes using SELECT queries before and after updates.
- Attempted an unsafe UPDATE on a practice copy.
- MySQL Safe Update Mode blocked it with Error 1175.

![alt text](screenshots/image-3.png)

## Task 2 – DELETE
- Created a practice copy of the books table.
- Deleted a selected record and verified its removal.
- Attempted to delete an author referenced by books.
- MySQL blocked the deletion with Error 1451 due to the foreign key RESTRICT constraint.
- Confirmed that the author and related books remained unchanged.

![alt text](screenshots/image-4.png)