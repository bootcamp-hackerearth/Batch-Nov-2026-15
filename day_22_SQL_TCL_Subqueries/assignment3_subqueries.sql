
USE library_practice;

-- 1. Scalar Subquery: Books above average price
SELECT *
FROM books
WHERE price > (SELECT AVG(price) FROM books);


-- 2. Table Subquery (IN): Books by authors from India
SELECT *
FROM books
WHERE author_id IN (
    SELECT id
    FROM authors
    WHERE country = 'India'
);


-- 3. SELECT-list Subquery: Book price with overall average
SELECT title, price,
       (SELECT AVG(price) FROM books) AS average_price
FROM books;


-- 4. Derived Table: Authors with average book price above 500
SELECT *
FROM (
    SELECT author_id, AVG(price) AS avg_price
    FROM books
    GROUP BY author_id
) AS author_averages
WHERE avg_price > 500;
