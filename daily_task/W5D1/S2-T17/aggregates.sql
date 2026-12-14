-- Query 1: Count total books
SELECT COUNT(*) AS total_books
FROM books;

-- Query 2: Count total members
SELECT COUNT(*) AS total_members
FROM members;

-- Query 3: Count total, returned and active loans
SELECT
    COUNT(*) AS total_loans,
    COUNT(return_date) AS returned_loans,
    COUNT(*) - COUNT(return_date) AS active_loans
FROM loans;

-- Query 4: Calculate book price statistics
SELECT
    AVG(price) AS average_book_price,
    MIN(price) AS lowest_book_price,
    MAX(price) AS highest_book_price,
    SUM(price) AS total_book_value
FROM books;

-- Query 5: Count books grouped by author
SELECT
    author,
    COUNT(*) AS total_books
FROM books
GROUP BY author;

-- Query 6: Find authors having more than one book
SELECT
    author,
    COUNT(*) AS total_books
FROM books
GROUP BY author
HAVING COUNT(*) > 1;

-- Query 7: Count loans for each member
SELECT
    m.member_id,
    m.name,
    COUNT(l.loan_id) AS total_loans
FROM members m
INNER JOIN loans l
    ON m.member_id = l.member_id
GROUP BY m.member_id, m.name;
 S
-- Query 8: Find members having more than one loan
SELECT
    m.member_id,
    m.name,
    COUNT(l.loan_id) AS total_loans
FROM members m
INNER JOIN loans l
    ON m.member_id = l.member_id
GROUP BY m.member_id, m.name
HAVING COUNT(l.loan_id) > 1;

-- Query 9: Classify returned loans as on time or late
SELECT
    loan_id,
    loan_date,
    return_date,
    CASE
        WHEN return_date IS NULL THEN 'Not Returned'
        WHEN return_date <= DATE_ADD(loan_date, INTERVAL 14 DAY)
            THEN 'Returned On Time'
        ELSE 'Returned Late'
    END AS loan_status
FROM loans;

-- Query 10: Classify loans as returned, on time or overdue
SELECT
    loan_id,
    loan_date,
    return_date,
    CASE
        WHEN return_date IS NOT NULL THEN 'Returned'
        WHEN CURDATE() <= DATE_ADD(loan_date, INTERVAL 14 DAY)
            THEN 'On Time'
        ELSE 'Overdue'
    END AS loan_status
FROM loans;