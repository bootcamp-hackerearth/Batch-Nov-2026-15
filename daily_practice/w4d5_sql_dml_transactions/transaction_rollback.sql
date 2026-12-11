-- W4D5: Loan Transaction with Forced Error & Rollback Verification (S2-T14)
USE library_db;

-- 1. Check state BEFORE transaction (Book 3 has available_copies = 4; total loans = 7)
SELECT 'BEFORE_TRANSACTION' AS stage, book_id, title, available_copies
FROM books
WHERE book_id = 3;

SELECT 'BEFORE_TRANSACTION' AS stage, COUNT(*) AS total_loans
FROM loans;

-- 2. Start transaction: decrement available_copies, then force a Foreign Key error
START TRANSACTION;

UPDATE books
SET available_copies = available_copies - 1
WHERE book_id = 3;

-- Forced error: member_id 9999 does not exist (violates fk_loans_member -> ERROR 1452)
INSERT INTO loans (book_id, member_id, loan_date, due_date)
VALUES (3, 9999, '2026-12-11', '2026-12-25');

-- Roll back the uncommitted UPDATE on books
ROLLBACK;

-- 3. Verify state AFTER ROLLBACK (Book 3 available_copies is still 4; total loans is still 7)
SELECT 'AFTER_ROLLBACK' AS stage, book_id, title, available_copies
FROM books
WHERE book_id = 3;

SELECT 'AFTER_ROLLBACK' AS stage, COUNT(*) AS total_loans
FROM loans;
