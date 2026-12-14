USE library_practice;

SELECT
    b.title,
    r.rating
FROM books AS b
LEFT JOIN reviews AS r
ON b.id = r.book_id;

SELECT b.title
FROM books AS b
LEFT JOIN reviews AS r
ON b.id = r.book_id
WHERE r.id IS NULL;

SELECT
    b.title,
    r.rating
FROM books AS b
RIGHT JOIN reviews AS r
ON b.id = r.book_id;

SELECT
    b.title,
    r.rating
FROM reviews AS r
LEFT JOIN books AS b
ON r.book_id = b.id;

SELECT
    a.name AS author,
    b.title AS book,
    r.rating
FROM authors AS a
LEFT JOIN books AS b
ON a.id = b.author_id
LEFT JOIN reviews AS r
ON b.id = r.book_id;
