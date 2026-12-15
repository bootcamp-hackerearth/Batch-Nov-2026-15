-- S2-T17 (W5D1): SQL Aggregates, GROUP BY, HAVING, and CASE
USE library_db;

-- ============================================================================
-- PART 1: Book, Member & Loan Statistics
-- ============================================================================

-- Query 1: Overall book inventory statistics
SELECT
    COUNT(*) AS total_titles,
    SUM(total_copies) AS total_copies,
    SUM(available_copies) AS available_copies,
    SUM(total_copies - available_copies) AS checked_out_copies,
    ROUND(AVG(published_year), 0) AS avg_published_year
FROM books;

-- Query 2: Member count broken down by account status
SELECT
    status,
    COUNT(*) AS member_count
FROM members
GROUP BY status;

-- Query 3: Overall loan statistics (total, returned, active, date range)
SELECT
    COUNT(*) AS total_loans,
    COUNT(return_date) AS returned_loans,
    COUNT(*) - COUNT(return_date) AS active_loans,
    MIN(loan_date) AS earliest_loan_date,
    MAX(due_date) AS latest_due_date
FROM loans;

-- ============================================================================
-- PART 2: GROUP BY and HAVING
-- ============================================================================

-- Query 4: Group books by author with title count and copy totals
SELECT
    author,
    COUNT(*) AS book_count,
    SUM(total_copies) AS total_copies,
    MIN(published_year) AS earliest_book,
    MAX(published_year) AS latest_book
FROM books
GROUP BY author
ORDER BY book_count DESC, author ASC;

-- Query 5: Authors with more than 1 book in the catalog (HAVING)
SELECT
    author,
    COUNT(*) AS book_count,
    SUM(total_copies) AS total_copies
FROM books
GROUP BY author
HAVING COUNT(*) > 1
ORDER BY book_count DESC;

-- Query 6: Group members by their total loan count (includes members with 0 loans)
SELECT
    m.member_id,
    m.full_name,
    COUNT(l.loan_id) AS loan_count
FROM members m
LEFT JOIN loans l ON m.member_id = l.member_id
GROUP BY m.member_id, m.full_name
ORDER BY loan_count DESC, m.full_name ASC;

-- Query 7: Members who have borrowed at least 2 books (HAVING)
SELECT
    m.member_id,
    m.full_name,
    COUNT(l.loan_id) AS loan_count
FROM members m
INNER JOIN loans l ON m.member_id = l.member_id
GROUP BY m.member_id, m.full_name
HAVING COUNT(l.loan_id) >= 2
ORDER BY loan_count DESC;

-- ============================================================================
-- PART 3: CASE Classification (returned, on_time, overdue)
-- ============================================================================

-- Query 8: Classify every loan as 'returned', 'on_time', or 'overdue'
SELECT
    l.loan_id,
    m.full_name,
    b.title,
    l.loan_date,
    l.due_date,
    l.return_date,
    CASE
        WHEN l.return_date IS NOT NULL THEN 'returned'
        WHEN CURDATE() <= l.due_date THEN 'on_time'
        ELSE 'overdue'
    END AS loan_status
FROM loans l
INNER JOIN members m ON l.member_id = m.member_id
INNER JOIN books b ON l.book_id = b.book_id
ORDER BY l.loan_id ASC;

-- Query 9: Count loans per CASE classification
SELECT
    CASE
        WHEN return_date IS NOT NULL THEN 'returned'
        WHEN CURDATE() <= due_date THEN 'on_time'
        ELSE 'overdue'
    END AS loan_status,
    COUNT(*) AS loan_count
FROM loans
GROUP BY loan_status
ORDER BY loan_count DESC;

-- Query 10: Per-member loan status summary using conditional aggregation (SUM + CASE)
SELECT
    m.member_id,
    m.full_name,
    COUNT(l.loan_id) AS total_loans,
    SUM(CASE WHEN l.return_date IS NOT NULL THEN 1 ELSE 0 END) AS returned_count,
    SUM(CASE WHEN l.return_date IS NULL AND CURDATE() <= l.due_date THEN 1 ELSE 0 END) AS on_time_count,
    SUM(CASE WHEN l.return_date IS NULL AND CURDATE() > l.due_date THEN 1 ELSE 0 END) AS overdue_count
FROM members m
LEFT JOIN loans l ON m.member_id = l.member_id
GROUP BY m.member_id, m.full_name
ORDER BY total_loans DESC, m.full_name ASC;