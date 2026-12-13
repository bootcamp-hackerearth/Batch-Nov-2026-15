# SQL DML, Queries & Transactions

## 1. SQL DML (Data Manipulation Language)

DML is used to insert, retrieve, update, and delete data stored in database tables.

### Main DML Commands

- **INSERT** – Adds new records into a table.
- **UPDATE** – Modifies existing records.
- **DELETE** – Removes records from a table.
- **SELECT** – Retrieves records from a table (often classified separately as DQL).

## 2. Basic SQL Queries

### SELECT
Used to retrieve data.

```sql
SELECT * FROM books;
```

### WHERE
Filters records based on a condition.

```sql
SELECT * FROM books
WHERE published_year > 2020;
```

### ORDER BY
Sorts query results.

```sql
SELECT * FROM books
ORDER BY title ASC;
```

### LIMIT and OFFSET
Used for pagination.

```sql
SELECT * FROM books
LIMIT 5 OFFSET 5;
```

## 3. INSERT, UPDATE and DELETE

### INSERT

```sql
INSERT INTO books (title, published_year)
VALUES ('Python Basics', 2024);
```

### UPDATE

```sql
UPDATE books
SET published_year = 2025
WHERE title = 'Python Basics';
```

### DELETE

```sql
DELETE FROM books
WHERE title = 'Python Basics';
```

**Important:** Always use a WHERE condition when updating or deleting specific records.

## 4. SQL Transactions

A transaction is a group of SQL operations treated as one unit of work.

### Transaction Commands

- **START TRANSACTION** – Begins a transaction.
- **COMMIT** – Saves the changes permanently.
- **ROLLBACK** – Cancels uncommitted changes.
- **SAVEPOINT** – Creates a point to which a transaction can be rolled back.

### Example

```sql
START TRANSACTION;

UPDATE books
SET available_copies = available_copies - 1
WHERE book_id = 1;

COMMIT;
```

To cancel changes:

```sql
ROLLBACK;
```

## 5. ACID Properties

ACID ensures reliable database transactions.

- **Atomicity:** All operations succeed or none are applied.
- **Consistency:** Data remains valid after a transaction.
- **Isolation:** Concurrent transactions do not interfere incorrectly.
- **Durability:** Committed changes are permanently saved.
