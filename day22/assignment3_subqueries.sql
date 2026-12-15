USE library_practice;

SELECT title, price
FROM books
WHERE price > (
    SELECT AVG(price)
    FROM books
);


SELECT title, price
FROM books
WHERE author_id IN (
    SELECT id
    FROM authors
    WHERE country = 'UK'
);


SELECT
    title,
    price,
    (SELECT AVG(price) FROM books) AS overall_average
FROM books;


SELECT author_name, average_price
FROM (
    SELECT
        a.name AS author_name,
        AVG(b.price) AS average_price
    FROM authors AS a
    INNER JOIN books AS b
    ON a.id = b.author_id
    GROUP BY a.id, a.name
) AS author_prices
WHERE average_price > 500;


SELECT b.title, b.price
FROM books AS b
INNER JOIN authors AS a
ON b.author_id = a.id
WHERE a.country = 'UK';

SELECT
    a.name AS author_name,
    AVG(b.price) AS average_price
FROM authors AS a
INNER JOIN books AS b
ON a.id = b.author_id
GROUP BY a.id, a.name;