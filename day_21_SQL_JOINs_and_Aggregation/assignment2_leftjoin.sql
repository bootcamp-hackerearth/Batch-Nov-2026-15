
USE library_practice;


-- LEFT JOIN - Every book with its reviews

SELECT
    b.id AS book_id,
    b.title AS book_title,
    r.rating AS review_rating
FROM books b
LEFT JOIN reviews r
    ON b.id = r.book_id;


-- Count rows returned by LEFT JOIN

SELECT COUNT(*) AS left_join_count
FROM books b
LEFT JOIN reviews r
    ON b.id = r.book_id;


-- Compare with INNER JOIN count

SELECT COUNT(*) AS inner_join_count
FROM books b
INNER JOIN reviews r
    ON b.id = r.book_id;


-- Find books with zero reviews

SELECT
    b.id AS book_id,
    b.title AS book_title
FROM books b
LEFT JOIN reviews r
    ON b.id = r.book_id
WHERE r.id IS NULL;


-- RIGHT JOIN example

SELECT
    b.title AS book_title,
    r.rating AS review_rating
FROM reviews r
RIGHT JOIN books b
    ON r.book_id = b.id;


-- Equivalent LEFT JOIN with table order swapped

SELECT
    b.title AS book_title,
    r.rating AS review_rating
FROM books b
LEFT JOIN reviews r
    ON b.id = r.book_id;


-- Both queries should return the same results.
