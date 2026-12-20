USE library_db;
-- Task 1: Books borrowed more than average

SELECT
    b.book_id,
    b.title,
    COUNT(l.loan_id) AS total_borrowed
FROM books b
LEFT JOIN loans l
    ON b.book_id = l.book_id
GROUP BY b.book_id, b.title
HAVING COUNT(l.loan_id) > (
    SELECT AVG(book_count)
    FROM (
        SELECT COUNT(l2.loan_id) AS book_count
        FROM books b2
        LEFT JOIN loans l2
            ON b2.book_id = l2.book_id
        GROUP BY b2.book_id
    ) AS average_counts
);
-- Task 2: Members with an active loan

SELECT
    m.member_id,
    m.name,
    m.email
FROM members m
WHERE EXISTS (
    SELECT 1
    FROM loans l
    WHERE l.member_id = m.member_id
      AND l.return_date IS NULL
);
-- Task 3: Each member's latest loan

SELECT
    m.member_id,
    m.name,
    l.loan_id,
    l.book_id,
    l.loan_date,
    l.due_date,
    l.return_date
FROM members m
JOIN loans l
    ON m.member_id = l.member_id
WHERE l.loan_date = (
    SELECT MAX(l2.loan_date)
    FROM loans l2
    WHERE l2.member_id = m.member_id
);
-- Task 4A: Books borrowed more than average using WITH

WITH book_counts AS (
    SELECT
        b.book_id,
        b.title,
        COUNT(l.loan_id) AS total_borrowed
    FROM books b
    LEFT JOIN loans l
        ON b.book_id = l.book_id
    GROUP BY b.book_id, b.title
),
average_count AS (
    SELECT AVG(total_borrowed) AS avg_borrowed
    FROM book_counts
)
SELECT
    bc.book_id,
    bc.title,
    bc.total_borrowed
FROM book_counts bc
CROSS JOIN average_count ac
WHERE bc.total_borrowed > ac.avg_borrowed;
-- Task 4B: Members with active loans using WITH

WITH active_loans AS (
    SELECT
        member_id,
        loan_id,
        book_id,
        loan_date,
        due_date
    FROM loans
    WHERE return_date IS NULL
)
SELECT
    m.member_id,
    m.name,
    m.email,
    al.loan_id,
    al.book_id,
    al.loan_date,
    al.due_date
FROM members m
JOIN active_loans al
    ON m.member_id = al.member_id;