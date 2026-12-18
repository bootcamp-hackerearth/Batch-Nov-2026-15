
USE library_practice;

-- 1. Correlated Subquery: Books priced above their author's average
SELECT *
FROM books b
WHERE b.price > (
    SELECT AVG(b2.price)
    FROM books b2
    WHERE b2.author_id = b.author_id
);


-- 2. Derived Table JOIN: Same result using JOIN
SELECT b.*
FROM books b
JOIN (
    SELECT author_id, AVG(price) AS avg_price
    FROM books
    GROUP BY author_id
) AS author_avg
ON b.author_id = author_avg.author_id
WHERE b.price > author_avg.avg_price;


-- 3. Second Correlated Subquery:
-- Find authors who have more books than the average number of books per author.
-- It is correlated because the inner query uses a.author_id
-- from the outer query to count books for each author.

SELECT a.id, a.name
FROM authors a
WHERE (
    SELECT COUNT(*)
    FROM books b
    WHERE b.author_id = a.id
) > (
    SELECT AVG(book_count)
    FROM (
        SELECT COUNT(*) AS book_count
        FROM books
        GROUP BY author_id
    ) AS author_counts
);
