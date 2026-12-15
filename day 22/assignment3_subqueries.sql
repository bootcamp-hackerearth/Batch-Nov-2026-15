USE library_practice;


-- TASK 1: Scalar subquery — books priced above the overall average price

SELECT id, title, price
FROM books
WHERE price > (SELECT AVG(price) FROM books);


-- TASK 2: Table subquery with IN — books by authors from a specific country

SELECT id, title, price, author_id
FROM books
WHERE author_id IN (
    SELECT id
    FROM authors
    WHERE country = 'India'
);

-- TASK 3: SELECT-list subquery — each book's price alongside overall average

SELECT
    title,
    price,
    ROUND((SELECT AVG(price) FROM books), 2) AS overall_avg_price
FROM books;


-- TASK 4: Derived table (FROM-clause subquery) — avg price per author, filtered

SELECT author_id, ROUND(avg_price, 2) AS avg_price
FROM (
    SELECT author_id, AVG(price) AS avg_price
    FROM books
    GROUP BY author_id
) AS author_averages
WHERE avg_price > 500.00;


-- STRETCH: Rewrite Task 2 as an INNER JOIN and compare

SELECT b.id, b.title, b.price, b.author_id
FROM books AS b
INNER JOIN authors AS a ON b.author_id = a.id
WHERE a.country = 'India';

/*
Comparison comment:
Both queries return the exact same set of books. Because author_id in books
references a unique primary key (id) in authors, the INNER JOIN produces no
duplicate rows. Row order may differ unless an explicit ORDER BY is added,
since MySQL can choose different execution plans for IN vs INNER JOIN.
*/


-- REFLECTION: Unaliased derived table error

/*
Test query (run without alias to trigger the error):
SELECT author_id, avg_price
FROM (
    SELECT author_id, AVG(price) AS avg_price
    FROM books
    GROUP BY author_id
)
WHERE avg_price > 500.00;

