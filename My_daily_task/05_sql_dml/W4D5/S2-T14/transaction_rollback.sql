
USE library_db;

-- Check data before transaction
SELECT * FROM books WHERE book_id = 1;
SELECT * FROM loans ORDER BY loan_id;

-- Start transaction
START TRANSACTION;

-- Reduce available book copies
UPDATE books
SET available_copies = available_copies - 1
WHERE book_id = 1;

-- Insert a new loan
INSERT INTO loans
(loan_id, book_id, member_id, loan_date, due_date, return_date)
VALUES
(99, 1, 1, '2026-12-13', '2026-12-27', NULL);

--  Force an error by inserting the same primary key again
-- This statement should fail with a duplicate primary-key error.
INSERT INTO loans
(loan_id, book_id, member_id, loan_date, due_date, return_date)
VALUES
(99, 1, 2, '2026-12-13', '2026-12-27', NULL);

-- After the error, execute this separately
ROLLBACK;

-- Step 7: Verify data after rollback
SELECT * FROM books WHERE book_id = 1;
SELECT * FROM loans ORDER BY loan_id;
