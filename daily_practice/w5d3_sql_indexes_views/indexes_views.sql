-- W5D3: SQL Indexes, EXPLAIN & Views on library_db (S2-T23)
USE library_db;

-- Drop existing indexes/views if re-running script
DROP VIEW IF EXISTS v_active_loan_details;
DROP VIEW IF EXISTS v_member_borrowing_summary;

-- 1. Create secondary & composite indexes for frequent join and filter columns
CREATE INDEX idx_books_author ON books(author);
CREATE INDEX idx_members_status ON members(membership_status);
CREATE INDEX idx_loans_member_return ON loans(member_id, return_date);
CREATE INDEX idx_loans_book_return ON loans(book_id, return_date);

SHOW INDEX FROM books;
SHOW INDEX FROM loans;

-- 2. Verify index usage with EXPLAIN
EXPLAIN SELECT loan_id, book_id, loan_date, due_date
FROM loans
WHERE member_id = 1 AND return_date IS NULL;

-- 3. View 1: Detailed view of currently active (unreturned) loans
CREATE OR REPLACE VIEW v_active_loan_details AS
SELECT
    l.loan_id,
    b.isbn,
    b.title AS book_title,
    b.author,
    m.member_id,
    m.full_name AS member_name,
    m.email AS member_email,
    l.loan_date,
    l.due_date,
    DATEDIFF(CURDATE(), l.due_date) AS days_overdue
FROM loans l
INNER JOIN books b ON l.book_id = b.book_id
INNER JOIN members m ON l.member_id = m.member_id
WHERE l.return_date IS NULL;

-- 4. View 2: Aggregated borrowing summary per member
CREATE OR REPLACE VIEW v_member_borrowing_summary AS
SELECT
    m.member_id,
    m.full_name,
    m.email,
    m.membership_status,
    COUNT(l.loan_id) AS total_loans,
    SUM(CASE WHEN l.return_date IS NULL THEN 1 ELSE 0 END) AS active_loans
FROM members m
LEFT JOIN loans l ON m.member_id = l.member_id
GROUP BY m.member_id, m.full_name, m.email, m.membership_status;

-- 5. Query both views
SELECT * FROM v_active_loan_details ORDER BY due_date ASC;
SELECT * FROM v_member_borrowing_summary ORDER BY total_loans DESC, member_id ASC;
