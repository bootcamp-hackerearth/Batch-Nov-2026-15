# SQL DML, Queries & Transactions – S2-T13

## 1. What is DML?
DML stands for Data Manipulation Language. It is used to insert, update and delete records in database tables.

- INSERT – Add new records.
- UPDATE – Modify existing records.
- DELETE – Remove records.

## 2. What is a SELECT query?
SELECT retrieves data from database tables. WHERE filters records, ORDER BY sorts them, and LIMIT restricts the number of results.

## 3. Aggregate functions
Aggregate functions calculate values from multiple records:
- COUNT() – Count records.
- SUM() – Calculate total.
- AVG() – Calculate average.
- MIN() – Find minimum.
- MAX() – Find maximum.

GROUP BY groups records. HAVING filters the grouped results.

## 4. What is JOIN?
JOIN combines data from related tables. In MFG-CP-03, lot and genealogy_link can be joined to identify parent and child lots.

## 5. What is a transaction?
A transaction groups database operations into one logical unit.

- COMMIT – Save changes permanently.
- ROLLBACK – Undo uncommitted changes.
- SAVEPOINT – Create a point to which a transaction can roll back.

## 6. Subqueries and CTEs
A subquery is a query inside another query. A CTE is a named temporary result used within a SQL statement.

## 7. SQLAlchemy ORM
SQLAlchemy ORM maps Python classes to database tables. Models represent tables, sessions manage database operations, and methods such as add(), commit(), rollback() and delete() perform database work.
