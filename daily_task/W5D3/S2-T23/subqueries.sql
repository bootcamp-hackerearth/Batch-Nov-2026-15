CREATE DATABASE library_db;

USE library_db;
SELECT
    b.book_id,
    b.title,
    COUNT(l.loan_id) AS borrow_count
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
    ) AS book_counts
);

SELECT
    m.member_id,
    m.name,
    m.email
FROM members m
WHERE EXISTS (
    SELECT 1
    FROM loans l
    WHERE l.member_id = m.member_id
      AND l.return_date >= CURDATE()
);

SELECT
    l1.loan_id,
    l1.member_id,
    m.name,
    l1.book_id,
    b.title,
    l1.loan_date,
    l1.return_date
FROM loans l1
JOIN members m
    ON l1.member_id = m.member_id
JOIN books b
    ON l1.book_id = b.book_id
WHERE l1.loan_date = (
    SELECT MAX(l2.loan_date)
    FROM loans l2
    WHERE l2.member_id = l1.member_id
);


WITH book_borrow_counts AS (
    SELECT
        b.book_id,
        b.title,
        COUNT(l.loan_id) AS borrow_count
    FROM books b
    LEFT JOIN loans l
        ON b.book_id = l.book_id
    GROUP BY b.book_id, b.title
),
average_count AS (
    SELECT AVG(borrow_count) AS avg_borrow
    FROM book_borrow_counts
)
SELECT *
FROM book_borrow_counts
WHERE borrow_count > (
    SELECT avg_borrow
    FROM average_count
);

WITH active_members AS (
    SELECT DISTINCT member_id
    FROM loans
    WHERE return_date >= CURDATE()
)
SELECT
    m.member_id,
    m.name,
    m.email
FROM members m
JOIN active_members a
    ON m.member_id = a.member_id;


SELECT *
FROM members m
WHERE NOT EXISTS (
    SELECT 1
    FROM loans l
    WHERE l.member_id = m.member_id
);


SELECT *
FROM books b
WHERE NOT EXISTS (
    SELECT 1
    FROM loans l
    WHERE l.book_id = b.book_id
);


SELECT *
FROM members m
WHERE (
    SELECT COUNT(*)
    FROM loans l
    WHERE l.member_id = m.member_id
) > 1;