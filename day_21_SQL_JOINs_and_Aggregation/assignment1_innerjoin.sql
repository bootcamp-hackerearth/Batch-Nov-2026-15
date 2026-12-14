
USE library_practice;

-- Two-table INNER JOIN

SELECT
    b.title AS book_title,
    a.name AS author_name
FROM books b
INNER JOIN authors a
    ON b.author_id = a.id;


-- Create the reviews table

CREATE TABLE IF NOT EXISTS reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    rating INT,
    FOREIGN KEY (book_id) REFERENCES books(id)
);


-- Insert sample review records
-- Replace book_id values if necessary to match your existing books.

INSERT INTO reviews (book_id, rating)
VALUES
    (1, 5),
    (1, 4),
    (2, 3),
    (3, 5);


-- Three-table INNER JOIN Combine authors, books, and reviews.

SELECT
    a.name AS author_name,
    b.title AS book_title,
    r.rating AS review_rating
FROM authors a
INNER JOIN books b
    ON a.id = b.author_id
INNER JOIN reviews r
    ON b.id = r.book_id;


-- Count rows returned by the three-table JOIN.

SELECT COUNT(*) AS total_joined_rows
FROM authors a
INNER JOIN books b
    ON a.id = b.author_id
INNER JOIN reviews r
    ON b.id = r.book_id;


-- Compare with the total number of books.

SELECT COUNT(*) AS total_books
FROM books;