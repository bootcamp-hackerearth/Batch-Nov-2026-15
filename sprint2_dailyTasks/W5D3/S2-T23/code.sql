USE library_db;

SHOW TABLES;
DESCRIBE books;
DESCRIBE members;
DESCRIBE loans;

SELECT
    b.book_id,
    b.title,
    COUNT(l.loan_id) AS total_borrowed
FROM books b
LEFT JOIN loans l
    ON b.book_id = l.book_id
GROUP BY b.book_id, b.title
HAVING COUNT(l.loan_id) > (
    SELECT AVG(borrow_count)
    FROM (
        SELECT COUNT(l2.loan_id) AS borrow_count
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
      AND l.return_date IS NULL
);

SELECT
    m.member_id,
    m.name,
    l.loan_id,
    l.book_id,
    l.loan_date
FROM members m
INNER JOIN loans l
    ON m.member_id = l.member_id
WHERE l.loan_date = (
    SELECT MAX(l2.loan_date)
    FROM loans l2
    WHERE l2.member_id = m.member_id
);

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

WITH active_members AS (
    SELECT DISTINCT member_id
    FROM loans
    WHERE return_date IS NULL
)
SELECT
    m.member_id,
    m.name,
    m.email
FROM members m
INNER JOIN active_members am
    ON m.member_id = am.member_id;


