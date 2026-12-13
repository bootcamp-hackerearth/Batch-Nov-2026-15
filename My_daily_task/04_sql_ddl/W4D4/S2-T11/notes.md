# Library Management Database

Created a Library Management Database using MySQL with three related tables: `books`, `members`, and `loans`.

- Created a database using `CREATE DATABASE`.
- Created tables using `CREATE TABLE`.
- Defined primary keys and foreign key relationships.
- Applied `NOT NULL`, `UNIQUE`, `DEFAULT`, and `CHECK` constraints.
- Used `AUTO_INCREMENT` for automatic ID generation.
- Used `DESCRIBE`, `SHOW TABLES`, and `SELECT` to verify the schema and records.

![alt text](screenshots/image.png)

## 2. Table Relationships
- `books`: Stores book details, ISBN, and available copies.
- `members`: Stores member names, email addresses, and phone numbers.
- `loans`: Stores borrowing details and references books and members using foreign keys.

## 3. Constraint Testing
- Tested duplicate ISBN and email values using `UNIQUE`.
- Tested negative available copies using `CHECK`.
- Tested invalid due dates using `CHECK`.
- Verified that foreign keys maintain relationships between tables.

# Invalid INSERT Tests

## 1. Test Cases

### Test 1 – Duplicate ISBN
- Attempted to insert a book with an existing ISBN (`9780001`).
- The UNIQUE constraint prevented the duplicate record.

![alt](screenshots/image-1.png)

### Test 2 – Negative Available Copies
- Attempted to insert a book with `available_copies = -5`.
- The CHECK constraint prevented a negative quantity.

![alt](screenshots/image-2.png)

### Test 3 – Duplicate Email
- Attempted to register a member using an existing email (`vetha@gmail.com`).
- The UNIQUE constraint prevented duplicate email addresses.

![alt](screenshots/image-3.png)

### Test 4 – Invalid Due Date
- Attempted to insert a loan where the due date was earlier than the loan date.
- The CHECK constraint prevented the invalid date range.

![alt](screenshots/image-4.png)