USE library_practice;

SELECT
    b.title,
    b.author_id,
    b.price
FROM books AS b
WHERE b.price > (
    SELECT AVG(inner_b.price)
    FROM books AS inner_b
    WHERE inner_b.author_id = b.author_id
);


SELECT
    b.title,
    b.author_id,
    b.price
FROM books AS b
INNER JOIN (
    SELECT
        author_id,
        AVG(price) AS average_price
    FROM books
    GROUP BY author_id
) AS author_prices
ON b.author_id = author_prices.author_id
WHERE b.price > author_prices.average_price;


SELECT
    a.name,
    (
        SELECT COUNT(*)
        FROM books AS b
        WHERE b.author_id = a.id
    ) AS book_count
FROM authors AS a
WHERE (
    SELECT COUNT(*)
    FROM books AS b
    WHERE b.author_id = a.id
) > (
    SELECT AVG(author_book_count)
    FROM (
        SELECT COUNT(b2.id) AS author_book_count
        FROM authors AS a2
        LEFT JOIN books AS b2
        ON a2.id = b2.author_id
        GROUP BY a2.id
    ) AS author_counts
);


EXPLAIN
SELECT
    b.title,
    b.author_id,
    b.price
FROM books AS b
WHERE b.price > (
    SELECT AVG(inner_b.price)
    FROM books AS inner_b
    WHERE inner_b.author_id = b.author_id
);


EXPLAIN
SELECT
    b.title,
    b.author_id,
    b.price
FROM books AS b
INNER JOIN (
    SELECT
        author_id,
        AVG(price) AS average_price
    FROM books
    GROUP BY author_id
) AS author_prices
ON b.author_id = author_prices.author_id
WHERE b.price > author_prices.average_price;

