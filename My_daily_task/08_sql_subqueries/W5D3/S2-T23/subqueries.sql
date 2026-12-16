USE library_practice;


-- 1. Scalar Subquery
-- Find books with rating above average rating


SELECT b.id,
       b.title,
       r.rating
FROM books b
JOIN reviews r
    ON b.id = r.book_id
WHERE r.rating >
(
    SELECT AVG(rating)
    FROM reviews
);


-- 2. EXISTS Subquery
-- Find books that have at least one review

SELECT b.id,
       b.title
FROM books b
WHERE EXISTS
(
    SELECT 1
    FROM reviews r
    WHERE r.book_id = b.id
);


-- 3. Correlated Subquery
-- Find highest rated review for each book

SELECT r.id,
       r.book_id,
       r.rating
FROM reviews r
WHERE r.rating =
(
    SELECT MAX(r2.rating)
    FROM reviews r2
    WHERE r2.book_id = r.book_id
);


-- 4. WITH 
-- Average rating per book


WITH book_avg_rating AS
(
    SELECT book_id,
           AVG(rating) AS avg_rating
    FROM reviews
    GROUP BY book_id
)
SELECT b.id,
       b.title,
       bar.avg_rating
FROM books b
JOIN book_avg_rating bar
    ON b.id = bar.book_id;


-- 5. WITH 
-- Number of reviews per book


WITH review_count AS
(
    SELECT book_id,
           COUNT(*) AS total_reviews
    FROM reviews
    GROUP BY book_id
)
SELECT b.id,
       b.title,
       rc.total_reviews
FROM books b
JOIN review_count rc
    ON b.id = rc.book_id
ORDER BY rc.total_reviews DESC;


-- 6. Correlated Subquery
-- Find books priced above the average price of books by the same author


SELECT b1.id,
       b1.title,
       b1.price,
       b1.author_id
FROM books b1
WHERE b1.price >
(
    SELECT AVG(b2.price)
    FROM books b2
    WHERE b2.author_id = b1.author_id
);


-- 7. EXISTS Subquery
-- Find authors who have written books


SELECT a.id,
       a.name
FROM authors a
WHERE EXISTS
(
    SELECT 1
    FROM books b
    WHERE b.author_id = a.id
);