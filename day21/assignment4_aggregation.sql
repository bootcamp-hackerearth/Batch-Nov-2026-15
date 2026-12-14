USE library_practice;

SELECT COUNT(*) AS total_books
FROM books;

SELECT AVG(rating) AS average_rating
FROM reviews;

SELECT
    MIN(published_year) AS earliest_year,
    MAX(published_year) AS latest_year
FROM books;

SELECT COUNT(*) AS total_reviews
FROM reviews;

SELECT COUNT(rating) AS rated_reviews
FROM reviews;

SELECT
    a.name AS author,
    COUNT(b.id) AS book_count,
    AVG(b.published_year) AS avg_published_year
FROM authors AS a
INNER JOIN books AS b
ON a.id = b.author_id
GROUP BY a.id, a.name;

SELECT
    a.name AS author,
    COUNT(b.id) AS book_count
FROM authors AS a
INNER JOIN books AS b
ON a.id = b.author_id
WHERE COUNT(b.id) > 1
GROUP BY a.id, a.name;

SELECT
    a.name AS author,
    COUNT(b.id) AS book_count
FROM authors AS a
INNER JOIN books AS b
ON a.id = b.author_id
GROUP BY a.id, a.name
HAVING COUNT(b.id) > 1;

SELECT
    a.name AS author,
    COUNT(b.id) AS book_count
FROM authors AS a
INNER JOIN books AS b
ON a.id = b.author_id
WHERE b.published_year > 2000
GROUP BY a.id, a.name
HAVING COUNT(b.id) >= 2
ORDER BY book_count DESC;
