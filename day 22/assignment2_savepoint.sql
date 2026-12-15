USE library_practice;

-- ============================================================================
-- TASKS 1–3: Three inserts with SAVEPOINTs, deliberate failure, recovery
-- ============================================================================
START TRANSACTION;

-- Book 1 (assuming author_id = 1 exists)
INSERT INTO books (title, isbn, price, author_id)
VALUES ('Clean Code', '978-0132350884', 650.00, 1);
SAVEPOINT after_book_1;

-- Book 2
INSERT INTO books (title, isbn, price, author_id)
VALUES ('The Pragmatic Programmer', '978-0135957059', 720.00, 1);
SAVEPOINT after_book_2;

-- Book 3: Deliberately fails UNIQUE constraint (reuses Book 2's isbn)
INSERT INTO books (title, isbn, price, author_id)
VALUES ('Refactoring', '978-0135957059', 680.00, 1);

-- Recover to the checkpoint after Book 2 without losing Books 1 and 2
ROLLBACK TO SAVEPOINT after_book_2;

-- Retry Book 3 with a valid, unique ISBN
INSERT INTO books (title, isbn, price, author_id)
VALUES ('Refactoring', '978-0134757599', 680.00, 1);

COMMIT;

-- Confirm all three books are present
SELECT id, title, isbn, price
FROM books
WHERE isbn IN ('978-0132350884', '978-0135957059', '978-0134757599');

-- ============================================================================
-- STRETCH: Layered savepoints — rolling back to the FIRST savepoint
-- ============================================================================
START TRANSACTION;

INSERT INTO books (title, isbn, price, author_id)
VALUES ('Design Patterns', '978-0201633610', 800.00, 1);
SAVEPOINT sp_first;

INSERT INTO books (title, isbn, price, author_id)
VALUES ('Domain-Driven Design', '978-0321125217', 750.00, 1);
SAVEPOINT sp_second;

INSERT INTO books (title, isbn, price, author_id)
VALUES ('Working Effectively with Legacy Code', '978-0131177055', 690.00, 1);

-- Roll back to sp_first: discards BOTH the 2nd and 3rd inserts (and sp_second)
ROLLBACK TO SAVEPOINT sp_first;

COMMIT;

-- Verify only 'Design Patterns' survived
SELECT id, title, isbn
FROM books
WHERE isbn IN ('978-0201633610', '978-0321125217', '978-0131177055');

-- ============================================================================
-- REFLECTION
-- ============================================================================
/*
ROLLBACK ends the entire transaction and discards every change made since
START TRANSACTION, forcing you to redo all earlier valid steps from scratch.
ROLLBACK TO SAVEPOINT keeps the transaction open and only undoes statements
executed after that named checkpoint. Everything staged before the savepoint
(such as Books 1 and 2 above) survives and remains ready to be committed.
*/