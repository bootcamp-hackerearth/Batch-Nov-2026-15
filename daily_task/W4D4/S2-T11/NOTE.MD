# S2-T11 – SQL DDL Guided Hands-on Exercise

## Objective
To understand SQL DDL concepts by creating a library database, tables, and constraints using MySQL.

## 1. Database Creation
Created a database named `library_db`.

```sql
CREATE DATABASE library_db;
USE library_db;
```

## 2. Tables Created

Created three tables:

1. **books** – Stores book details such as book ID, title, author, ISBN, and price.
2. **members** – Stores library member details such as member ID, name, email, and phone.
3. **loans** – Stores borrowing details, including book ID, member ID, loan date, and return date.

## 3. Constraints Used

- PRIMARY KEY – Uniquely identifies each record.
- FOREIGN KEY – Connects related tables.
- NOT NULL – Prevents empty values.
- UNIQUE – Prevents duplicate email addresses and ISBN values.
- CHECK – Ensures price is positive and return date is not earlier than loan date.

## 4. Testing

- Inserted sample records into all three tables.
- Verified the records using SELECT queries.
- Tested invalid inserts for duplicate email, duplicate ISBN, negative price, invalid return date, and invalid foreign key.
- Verified that the database constraints reject invalid data.



The following screenshot shows MySQL Workbench connected to the database and successfully displaying records from the books, members, and loans tables.

![MySQL Workbench execution screenshot](image.png)
