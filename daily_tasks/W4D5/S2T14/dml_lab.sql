-- S2-T14: SQL DML, Queries & Transactions Guided Lab
USE library_db;

-- ==========================================
-- 1. INSERT (Single-row & Multi-row)
-- ==========================================
INSERT INTO members (full_name, email, status) VALUES
    ('Faiz', 'faiz@example.com', 'active'),
    ('Alice', 'alice@example.com', 'active'),
    ('Bob', 'bob@example.com', 'active'),
    ('Charlie', 'charlie@example.com', 'suspended');

INSERT INTO books (isbn, title, author, total_copies, available_copies, published_year) VALUES
    ('978-0132350884', 'Clean Code', 'Robert C. Martin', 4, 3, 2008),
    ('978-0201616224', 'The Pragmatic Programmer', 'Andrew Hunt', 3, 2, 1999),
    ('978-1491950357', 'Designing Data-Intensive Applications', 'Martin Kleppmann', 5, 5, 2017),
    ('978-0135957059', 'Clean Architecture', 'Robert C. Martin', 2, 1, 2017),
    ('978-1492078005', 'Architecture Patterns with Python', 'Harry Percival', 3, 3, 2020),
    ('978-1098104030', 'Fluent Python', 'Luciano Ramalho', 4, 4, 2022);

INSERT INTO loans (book_id, member_id, loan_date, due_date, return_date) VALUES
    (1, 1, '2026-12-01', '2026-12-15', NULL),
    (2, 2, '2026-12-02', '2026-12-16', '2026-12-10'),
    (4, 3, '2026-12-05', '2026-12-19', NULL);

-- ==========================================
-- 2. SELECT, Aliasing, Computed Columns & DISTINCT
-- ==========================================
-- Explicit columns + computed boolean alias
SELECT
    book_id,
    title,
    published_year,
    published_year >= 2017 AS is_recent
FROM books;

-- Unique authors only (collapses Robert C. Martin duplicates)
SELECT DISTINCT author FROM books;

-- ==========================================
-- 3. WHERE Filters & The NULL Trap
-- ==========================================
-- Comparison
SELECT title, published_year FROM books WHERE published_year > 2015;

-- BETWEEN (inclusive)
SELECT title, published_year FROM books WHERE published_year BETWEEN 2000 AND 2020;

-- IN
SELECT title, author FROM books WHERE author IN ('Robert C. Martin', 'Luciano Ramalho');

-- LIKE (starts with 'Clean')
SELECT title, author FROM books WHERE title LIKE 'Clean%';

-- Combined AND / OR with parentheses
SELECT title, available_copies, published_year
FROM books
WHERE published_year >= 2017 AND (available_copies >= 3 OR title LIKE '%Python%');

-- The NULL Trap: '= NULL' ALWAYS returns 0 rows
SELECT loan_id, book_id, return_date FROM loans WHERE return_date = NULL;

-- Correct NULL check: unreturned loans
SELECT loan_id, book_id, return_date FROM loans WHERE return_date IS NULL;

-- ==========================================
-- 4. ORDER BY, LIMIT & OFFSET (Pagination)
-- ==========================================
-- Sort by year DESC, then title ASC as tiebreaker
SELECT book_id, title, published_year
FROM books
ORDER BY published_year DESC, title ASC;

-- Pagination: per_page = 2
-- Page 1: OFFSET = (1 - 1) * 2 = 0
SELECT book_id, title FROM books ORDER BY book_id ASC LIMIT 2 OFFSET 0;

-- Page 2: OFFSET = (2 - 1) * 2 = 2
SELECT book_id, title FROM books ORDER BY book_id ASC LIMIT 2 OFFSET 2;

-- Page 3: OFFSET = (3 - 1) * 2 = 4
SELECT book_id, title FROM books ORDER BY book_id ASC LIMIT 2 OFFSET 4;

-- ==========================================
-- 5. UPDATE (SELECT-First Safety Habit)
-- ==========================================
-- Step 1: Confirm target row
SELECT loan_id, book_id, return_date FROM loans WHERE loan_id = 1;

-- Step 2: Update with the identical WHERE clause
UPDATE loans SET return_date = '2026-12-14' WHERE loan_id = 1;

-- Step 3: Verify the change
SELECT loan_id, book_id, return_date FROM loans WHERE loan_id = 1;

-- ==========================================
-- 6. DELETE (SELECT-First Safety Habit)
-- ==========================================
-- Step 1: Confirm target row (Charlie has no loans)
SELECT member_id, full_name, status FROM members WHERE status = 'suspended';

-- Step 2: Delete with the identical WHERE clause
DELETE FROM members WHERE status = 'suspended';

-- Step 3: Verify deletion
SELECT member_id, full_name, status FROM members WHERE status = 'suspended';

-- ==========================================
-- 7. TRANSACTIONS (ROLLBACK vs COMMIT)
-- ==========================================
-- Demo A: ROLLBACK undoes an accidental/aborted change
START TRANSACTION;
UPDATE books SET available_copies = 0 WHERE book_id = 1;
SELECT book_id, title, available_copies FROM books WHERE book_id = 1; -- shows 0
ROLLBACK;
SELECT book_id, title, available_copies FROM books WHERE book_id = 1; -- restored to 3!

-- Demo B: COMMIT saves a multi-step checkout atomically
START TRANSACTION;
INSERT INTO loans (book_id, member_id, loan_date, due_date)
VALUES (3, 1, '2026-12-14', '2026-12-28');
UPDATE books SET available_copies = available_copies - 1 WHERE book_id = 3;
COMMIT;

-- Verify both tables updated together
SELECT book_id, title, available_copies FROM books WHERE book_id = 3;
SELECT * FROM loans WHERE book_id = 3;