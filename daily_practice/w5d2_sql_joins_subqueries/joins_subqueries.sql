-- W5D2: SQL Joins & Subqueries on library_db (S2-T20)
USE library_db;

-- Query 1: INNER JOIN - Active (unreturned) loans with member name and book title
SELECT
    l.loan_id,
    m.full_name AS member_name,
    b.title AS book_title,
    l.loan_date,
    l.due_date
FROM loans l
INNER JOIN members m ON l.member_id = m.member_id
INNER JOIN books b ON l.book_id = b.book_id
WHERE l.return_date IS NULL
ORDER BY l.due_date ASC;

-- Query 2: LEFT JOIN - All books and their total borrow count (including 0-loan books)
SELECT
    b.book_id,
    b.title,
    b.available_copies,
    COUNT(l.loan_id) AS times_loaned
FROM books b
LEFT JOIN loans l ON b.book_id = l.book_id
GROUP BY b.book_id, b.title, b.available_copies
ORDER BY times_loaned DESC, b.title ASC;

-- Query 3: LEFT JOIN Anti-Join - Members who have never borrowed any book
SELECT
    m.member_id,
    m.full_name,
    m.email,
    m.membership_status
FROM members m
LEFT JOIN loans l ON m.member_id = l.member_id
WHERE l.loan_id IS NULL
ORDER BY m.member_id;

-- Query 4: RIGHT JOIN - All members and any loans associated with them
SELECT
    m.member_id,
    m.full_name,
    l.loan_id,
    l.loan_date,
    l.return_date
FROM loans l
RIGHT JOIN members m ON l.member_id = m.member_id
ORDER BY m.member_id, l.loan_id;

-- Query 5: Multi-table JOIN + GROUP BY - Borrowing summary per active member
SELECT
    m.member_id,
    m.full_name,
    m.email,
    COUNT(l.loan_id) AS total_loans,
    SUM(CASE WHEN l.return_date IS NULL THEN 1 ELSE 0 END) AS active_loans
FROM members m
INNER JOIN loans l ON m.member_id = l.member_id
WHERE m.membership_status = 'active'
GROUP BY m.member_id, m.full_name, m.email
ORDER BY total_loans DESC;

-- Query 6: IN Subquery - Books that currently have at least one unreturned loan
SELECT
    book_id,
    isbn,
    title,
    author
FROM books
WHERE book_id IN (
    SELECT DISTINCT book_id
    FROM loans
    WHERE return_date IS NULL
)
ORDER BY title;

-- Query 7: NOT EXISTS Correlated Subquery - Books that have never been loaned
SELECT
    b.book_id,
    b.isbn,
    b.title,
    b.available_copies
FROM books b
WHERE NOT EXISTS (
    SELECT 1
    FROM loans l
    WHERE l.book_id = b.book_id
);

-- Query 8: Scalar Subquery - Books with above-average total_copies
SELECT
    book_id,
    title,
    author,
    total_copies
FROM books
WHERE total_copies > (
    SELECT AVG(total_copies)
    FROM books
)
ORDER BY total_copies DESC;
