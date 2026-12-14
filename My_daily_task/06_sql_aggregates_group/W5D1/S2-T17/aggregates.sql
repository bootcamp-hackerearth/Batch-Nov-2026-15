USE library_db;


-- 1. Count total number of books
SELECT COUNT(*) AS total_books
FROM books;


-- 2. Count total number of members
SELECT COUNT(*) AS total_members
FROM members;


-- 3. Calculate overall loan statistics
SELECT
    COUNT(*) AS total_loans,
    SUM(CASE WHEN return_date IS NOT NULL THEN 1 ELSE 0 END) AS returned_loans,
    SUM(CASE WHEN return_date IS NULL THEN 1 ELSE 0 END) AS active_loans
FROM loans;


-- 4. Calculate average number of loans per borrowing member
SELECT
    COUNT(loan_id) AS total_loans,
    COUNT(DISTINCT member_id) AS borrowing_members,
    ROUND(
        COUNT(loan_id) / NULLIF(COUNT(DISTINCT member_id), 0),
        2
    ) AS average_loans_per_member
FROM loans;


-- 5. Group books by author and count their books
SELECT
    author,
    COUNT(*) AS total_books
FROM books
GROUP BY author
ORDER BY total_books DESC;


-- 6. Find authors who have more than one book
SELECT
    author,
    COUNT(*) AS total_books
FROM books
GROUP BY author
HAVING COUNT(*) > 1;


-- 7. Group members by their loan count
SELECT
    m.member_id,
    m.name,
    COUNT(l.loan_id) AS total_loans
FROM members m
LEFT JOIN loans l
    ON m.member_id = l.member_id
GROUP BY m.member_id, m.name
ORDER BY total_loans DESC;


-- 8. Find members who borrowed more than one book
SELECT
    m.member_id,
    m.name,
    COUNT(l.loan_id) AS total_loans
FROM members m
JOIN loans l
    ON m.member_id = l.member_id
GROUP BY m.member_id, m.name
HAVING COUNT(l.loan_id) > 1;


-- 9. Classify loans as Returned, On time or Overdue
SELECT
    loan_id,
    member_id,
    book_id,
    loan_date,
    due_date,
    return_date,
    CASE
        WHEN return_date IS NOT NULL THEN 'Returned'
        WHEN due_date < CURDATE() THEN 'Overdue'
        ELSE 'On time'
    END AS loan_status
FROM loans;


-- 10. Count loans in each status category
SELECT
    CASE
        WHEN return_date IS NOT NULL THEN 'Returned'
        WHEN due_date < CURDATE() THEN 'Overdue'
        ELSE 'On time'
    END AS loan_status,
    COUNT(*) AS total_loans
FROM loans
GROUP BY loan_status;
