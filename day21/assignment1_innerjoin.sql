USE library_practice;

CREATE TABLE reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT,
    rating INT,
    FOREIGN KEY (book_id) REFERENCES books(id)
);

INSERT INTO reviews (book_id, rating)
SELECT id, 5
FROM books
ORDER BY id
LIMIT 1;

INSERT INTO reviews (book_id, rating)
SELECT id, 4
FROM books
ORDER BY id
LIMIT 1 OFFSET 1;

INSERT INTO reviews (book_id, rating)
SELECT id, 3
FROM books
ORDER BY id
LIMIT 1 OFFSET 2;

INSERT INTO reviews (book_id, rating)
SELECT id, NULL
FROM books
ORDER BY id
LIMIT 1 OFFSET 3;

SELECT b.title, a.name AS author
FROM books AS b
INNER JOIN authors AS a
ON b.author_id = a.id;

SELECT
    a.name AS author,
    b.title AS book,
    r.rating
FROM authors AS a
INNER JOIN books AS b
ON a.id = b.author_id
INNER JOIN reviews AS r
ON b.id = r.book_id;

SELECT COUNT(*) AS joined_rows
FROM authors AS a
INNER JOIN books AS b
ON a.id = b.author_id
INNER JOIN reviews AS r
ON b.id = r.book_id;

SELECT COUNT(*) AS total_books
FROM books;
