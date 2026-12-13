
USE library_practice;

-- 1: UPDATE SAFELY

-- Add price column (run this only once)
ALTER TABLE books
ADD COLUMN price DECIMAL(10,2) NOT NULL DEFAULT 500.00;

-- 1. SINGLE-ROW UPDATE

-- SELECT BEFORE UPDATE
SELECT id, title, price
FROM books
WHERE id = 1;

UPDATE books
SET price = 550.00
WHERE id = 1;

-- SELECT AFTER UPDATE
SELECT id, title, price
FROM books
WHERE id = 1;



-- 2. MULTI-COLUMN UPDATE ON ONE ROW
-- SELECT BEFORE UPDATE
SELECT id, title, price, status
FROM books
WHERE id = 2;


UPDATE books
SET price = 600.00,
    status = 'available'
WHERE id = 2;

-- SELECT AFTER UPDATE
SELECT id, title, price, status
FROM books
WHERE id = 2;



-- 3. BATCH UPDATE
-- SELECT BEFORE UPDATE
SELECT id, title, author_id, price, status
FROM books
WHERE author_id = 4;


UPDATE books
SET price = price + 50.00,
    status = 'reviewed'
WHERE author_id = 4;

-- SELECT AFTER UPDATE
SELECT id, title, author_id, price, status
FROM books
WHERE author_id = 4;



-- 4. UNSAFE UPDATE ON A PRACTICE COPY ONLY

DROP TABLE IF EXISTS practice_update_copy;

CREATE TABLE practice_update_copy AS
SELECT * FROM books;

SELECT COUNT(*) AS rows_before
FROM practice_update_copy;



START TRANSACTION;

UPDATE practice_update_copy
SET price = 0
WHERE 1 = 1;


SELECT COUNT(*) AS rows_after_attempt,
       MIN(price) AS minimum_price
FROM practice_update_copy;

ROLLBACK;

-- ROLLBACK restores the practice copy to its original values.
SELECT COUNT(*) AS rows_after_rollback,
       MIN(price) AS minimum_price
FROM practice_update_copy;

