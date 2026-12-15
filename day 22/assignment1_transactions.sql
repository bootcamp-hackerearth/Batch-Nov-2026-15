USE library_practice;

-- ============================================================================
-- TASK 1: Insert a new author AND their first book in one transaction
-- ============================================================================
START TRANSACTION;

INSERT INTO authors (name, country)
VALUES ('Arundhati Roy', 'India');

-- Use LAST_INSERT_ID() to link the book to the newly inserted author
INSERT INTO books (title, isbn, price, author_id)
VALUES ('The God of Small Things', '978-0006550686', 450.00, LAST_INSERT_ID());

-- Verify both rows BEFORE committing
SELECT * FROM authors WHERE name = 'Arundhati Roy';
SELECT * FROM books WHERE isbn = '978-0006550686';

/*
-- Paste your verifying SELECT outputs here:
-- authors: ...
-- books:   ...
*/

COMMIT;

-- ============================================================================
-- TASK 2: Multi-row UPDATE verified inside transaction, then ROLLED BACK
-- ============================================================================
START TRANSACTION;

-- Apply a temporary 20% price hike across all books under 500
UPDATE books
SET price = ROUND(price * 1.20, 2)
WHERE price < 500.00;

-- Verify the changed prices INSIDE the transaction (before rollback)
SELECT id, title, price FROM books WHERE price < 600.00;

/*
-- Paste BEFORE-ROLLBACK SELECT output here:
-- ...
*/

ROLLBACK;

-- Verify the original prices are restored AFTER rollback
SELECT id, title, price FROM books WHERE price < 500.00;

/*
-- Paste AFTER-ROLLBACK SELECT output here:
-- ...
*/

-- ============================================================================
-- STRETCH: 3 related inserts where the 3rd violates a constraint
-- ============================================================================
START TRANSACTION;

INSERT INTO authors (name, country)
VALUES ('Vikram Seth', 'India');

SET @v_author_id = LAST_INSERT_ID();

INSERT INTO books (title, isbn, price, author_id)
VALUES ('A Suitable Boy', '978-0140251203', 899.00, @v_author_id);

-- 3rd insert: deliberately violates UNIQUE constraint on isbn
INSERT INTO books (title, isbn, price, author_id)
VALUES ('The Golden Gate', '978-0140251203', 550.00, @v_author_id);

-- In MySQL, a constraint error aborts only the failed statement, NOT the whole
-- transaction automatically. Issuing ROLLBACK discards the first two inserts too.
ROLLBACK;

-- Confirm none of the three inserts persisted
SELECT * FROM authors WHERE name = 'Vikram Seth';
SELECT * FROM books WHERE isbn = '978-0140251203';

/*
Explanation:
When the third INSERT fails with a duplicate-key error, MySQL rejects that single
statement while keeping the transaction open. Calling ROLLBACK explicitly undoes
both the first author insert and the second book insert, ensuring all-or-nothing
atomicity so no partial data is left behind.
*/

