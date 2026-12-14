USE library_practice;


SELECT COUNT(*) AS total_books
FROM books;

SELECT AVG(rating) AS average_rating
FROM reviews;

SELECT
    MIN(published_year) AS earliest_year,
    MAX(published_year) AS latest_year
FROM books;

SELECT
    SUM(rating) AS total_rating,
    MIN(rating) AS minimum_rating,
    MAX(rating) AS maximum_rating
FROM reviews;

SELECT
    COUNT(*) AS total_review_rows,
    COUNT(rating) AS reviews_with_rating
FROM reviews;



-- Book count and average published year per author

SELECT
    a.id AS author_id,
    a.name AS author_name,
    COUNT(b.id) AS book_count,
    AVG(b.published_year) AS avg_published_year
FROM authors a
LEFT JOIN books b
    ON a.id = b.author_id
GROUP BY a.id, a.name;


-- Authors having more than one book

SELECT
    a.id AS author_id,
    a.name AS author_name,
    COUNT(b.id) AS book_count
FROM authors a
INNER JOIN books b
    ON a.id = b.author_id
GROUP BY a.id, a.name
HAVING COUNT(b.id) > 1;


-- SELECT
--     a.name AS author_name,
--     COUNT(b.id) AS book_count
-- FROM authors a
-- INNER JOIN books b
--     ON a.id = b.author_id
-- WHERE COUNT(b.id) > 1
-- GROUP BY a.id, a.name;

SELECT
    a.id AS author_id,
    a.name AS author_name,
    COUNT(b.id) AS book_count
FROM authors a
INNER JOIN books b
    ON a.id = b.author_id
WHERE b.published_year > 2000
GROUP BY a.id, a.name
HAVING COUNT(b.id) >= 2
ORDER BY book_count DESC;
