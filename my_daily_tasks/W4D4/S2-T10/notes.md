# SQL DDL – Databases, Tables & Constraints

## 1. What is SQL?
- SQL stands for Structured Query Language.
- Used to communicate with relational databases.
- Helps create, manage, retrieve and modify data.

## 2. What is DDL?
- DDL stands for Data Definition Language.
- Used to define and modify the structure of a database.
- Deals with databases, tables and constraints.

**Common DDL Commands:**
- `CREATE` – Creates databases or tables.
- `ALTER` – Modifies existing table structure.
- `DROP` – Deletes a database or table.
- `TRUNCATE` – Removes all records from a table.

## 3. Database Operations

### Create a Database
```sql
CREATE DATABASE college;
```

### Select a Database
```sql
USE college;
```

### Delete a Database
```sql
DROP DATABASE college;
```

## 4. Tables

- A table stores data in rows and columns.
- Each column represents an attribute.
- Each row represents a record.

### Create a Table
```sql
CREATE TABLE students (
    student_id INT,
    name VARCHAR(100),
    age INT,
    email VARCHAR(100)
);
```

### View Tables
```sql
SHOW TABLES;
```

### View Table Structure
```sql
DESCRIBE students;
```

### Modify a Table (ALTER)

Add a new column:
```sql
ALTER TABLE students
ADD department VARCHAR(50);
```

Modify a column:
```sql
ALTER TABLE students
MODIFY name VARCHAR(150);
```

Delete a column:
```sql
ALTER TABLE students
DROP COLUMN age;
```

### Delete a Table
```sql
DROP TABLE students;
```

## 5. Constraints

Constraints are rules applied to table columns to maintain data accuracy and integrity.

| Constraint | Purpose |
|---|---|
| PRIMARY KEY | Uniquely identifies each record |
| FOREIGN KEY | Connects two tables |
| NOT NULL | Prevents NULL values |
| UNIQUE | Prevents duplicate values |
| DEFAULT | Assigns a default value |
| CHECK | Validates a condition |

### Example

```sql
CREATE TABLE students (
    student_id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE,
    age INT CHECK (age >= 18),
    status VARCHAR(20) DEFAULT 'Active'
);
```

## 6. Primary Key vs Foreign Key

**Primary Key**
- Uniquely identifies each row.
- Cannot contain NULL values.
- A table has only one primary key constraint (which can contain multiple columns).

**Foreign Key**
- Establishes a relationship between two tables.
- References a primary key or unique key in another table.
- Helps maintain referential integrity.

Example:

```sql
CREATE TABLE departments (
    dept_id INT PRIMARY KEY,
    dept_name VARCHAR(100)
);

CREATE TABLE employees (
    emp_id INT PRIMARY KEY,
    emp_name VARCHAR(100),
    dept_id INT,
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
);
```

## 7. Important Differences

| Command | What it does |
|---|---|
| DROP | Deletes the entire table structure and its data |
| TRUNCATE | Removes all rows but keeps the table structure |
| DELETE | Removes selected rows or all rows |

