# SQL DML – Seed Data, Queries & Transactions

## 1. Seed Data
- Seed data means sample records inserted into database tables.
- Used to test database operations.
- Inserted sample records into books, members and loans tables using INSERT.

## 2. SELECT Queries
- SELECT retrieves data from tables.
- WHERE filters records.
- ORDER BY sorts records.
- JOIN combines related tables.
- COUNT() calculates the number of records.
- GROUP BY groups records based on a column.
- IS NULL checks for missing values.

## 3. SQL Transactions
A transaction is a group of database operations treated as one unit.

### Transaction Commands
- START TRANSACTION – Begins a transaction.
- COMMIT – Saves changes permanently.
- ROLLBACK – Cancels uncommitted changes.
- SAVEPOINT – Creates a point for partial rollback.

## 4. Rollback Testing
- Started a transaction.
- Updated available book copies.
- Inserted a new loan record.
- Forced a duplicate primary-key error.
- Executed ROLLBACK.
- Verified that the original data remained unchanged.

![alt text](image.png)