-- Day 19 - Assignment 2
-- Constraints
-- POD 15

USE library_practice;

-- Drop the existing books table
DROP TABLE IF EXISTS books;

-- Recreate books table with constraints
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL,
    isbn VARCHAR(20) UNIQUE NOT NULL,
    author_id INT,
    status VARCHAR(20) DEFAULT 'unrated',

    CONSTRAINT chk_published_year
    CHECK (published_year BETWEEN 1450 AND 2100)
);

-- Display table structure
DESCRIBE books;

-- TEST 1: UNIQUE constraint
-- Error: ERROR 1062 (23000): Duplicate entry 'ISBN001'
-- for key 'books.isbn'

-- TEST 2: NOT NULL constraint
-- Error: ERROR 1364 (HY000): Field 'title'
-- doesn't have a default value
-- TEST 4: PRIMARY KEY constraint
-- Error: ERROR 1062 (23000): Duplicate entry '1'
-- for key 'books.PRIMARY'

/*
TEST RESULTS:

1. UNIQUE constraint:
   Duplicate ISBN was rejected.
   Error: ERROR 1062 (23000)

2. NOT NULL constraint:
   Missing title was rejected.
   Error: ERROR 1364 (HY000)

3. CHECK constraint:
   Published year 1200 was rejected.
   Error: ERROR 3819 (HY000)

4. PRIMARY KEY constraint:
   Duplicate ID was rejected.
   Error: ERROR 1062 (23000)

5. DEFAULT constraint:
   A valid book was inserted without specifying status.
   MySQL automatically assigned 'unrated'.

REFLECTION:

Python validation checks data before sending it to the database.
Database CHECK constraints provide another layer of protection.

For example, in a student management system, Python can
validate a student's marks before submission, while a database
CHECK constraint ensures marks remain within the allowed range.
Both layers help prevent invalid data.
*/