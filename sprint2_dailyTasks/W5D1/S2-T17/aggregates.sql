-- Query 1: Count the total number of books
SELECT COUNT(*) AS total_books
FROM books;
-- Query 2: Count the total number of registered members
SELECT COUNT(*) AS total_members
FROM members;
-- Query 3: Get total, returned, active and overdue loan counts
SELECT
    COUNT(*) AS total_loans,
    SUM(CASE WHEN return_date IS NOT NULL THEN 1 ELSE 0 END)
        AS returned_loans,
    SUM(CASE WHEN return_date IS NULL THEN 1 ELSE 0 END)
        AS active_loans,
    SUM(CASE
        WHEN return_date IS NULL AND due_date < CURDATE()
        THEN 1 ELSE 0
    END) AS overdue_loans
FROM loans;
-- Query 4: Count books and calculate average price for each author
SELECT
    author,
    COUNT(*) AS total_books,
    AVG(price) AS average_price
FROM books
GROUP BY author;
-- Query 5: Display authors who have written more than one book
SELECT
    author,
    COUNT(*) AS total_books
FROM books
GROUP BY author
HAVING COUNT(*) > 1;
-- Query 6: Display each member and their total loan count
SELECT
    m.member_id,
    m.name,
    COUNT(l.loan_id) AS total_loans
FROM members m
LEFT JOIN loans l
ON m.member_id = l.member_id
GROUP BY m.member_id, m.name;
-- Query 7: Display members who borrowed more than one book
SELECT
    m.member_id,
    m.name,
    COUNT(l.loan_id) AS total_loans
FROM members m
LEFT JOIN loans l
ON m.member_id = l.member_id
GROUP BY m.member_id, m.name
HAVING COUNT(l.loan_id) > 1;
-- Query 8: Classify loans as Returned, On Time or Overdue
SELECT
    loan_id,
    book_id,
    member_id,
    loan_date,
    due_date,
    return_date,
    CASE
        WHEN return_date IS NOT NULL THEN 'Returned'
        WHEN due_date < CURDATE() THEN 'Overdue'
        ELSE 'On Time'
    END AS loan_status
FROM loans;
-- Query 9: Calculate the number of loans in each status
SELECT
    CASE
        WHEN return_date IS NOT NULL THEN 'Returned'
        WHEN due_date < CURDATE() THEN 'Overdue'
        ELSE 'On Time'
    END AS loan_status,
    COUNT(*) AS total_loans
FROM loans
GROUP BY loan_status;
-- Query 10: Calculate the percentage of loans in each status
SELECT
    loan_status,
    COUNT(*) AS total_loans,
    ROUND(
        COUNT(*) * 100.0 / (SELECT COUNT(*) FROM loans),
        2
    ) AS percentage
FROM (
    SELECT
        CASE
            WHEN return_date IS NOT NULL THEN 'Returned'
            WHEN due_date < CURDATE() THEN 'Overdue'
            ELSE 'On Time'
        END AS loan_status
    FROM loans
) AS loan_summary
GROUP BY loan_status;