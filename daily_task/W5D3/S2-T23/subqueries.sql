 
USE library_db;
SELECT *
FROM books
WHERE price > (
    SELECT AVG(price)
    FROM books
);


SELECT *
FROM books
WHERE price = (
    SELECT MAX(price)
    FROM books
);

SELECT *
FROM members m
WHERE EXISTS (
    SELECT *
    FROM loans l
    WHERE l.member_id = m.member_id
    AND l.return_date >= CURDATE()
);

SELECT *
FROM loans l
WHERE loan_date = (
    SELECT MAX(loan_date)
    FROM loans
    WHERE member_id = l.member_id
);

WITH book_count AS (
    SELECT book_id, COUNT(*) AS total
    FROM loans
    GROUP BY book_id
)
SELECT *
FROM book_count
WHERE total > (
    SELECT AVG(total)
    FROM book_count
);