
CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;

DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;

CREATE TABLE authors (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(50)
);

CREATE TABLE books (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL
        CHECK (published_year BETWEEN 1450 AND 2100),
    isbn VARCHAR(20) NOT NULL UNIQUE,
    author_id INT NOT NULL,
    status VARCHAR(20) DEFAULT 'unrated',

    CONSTRAINT fk_books_authors
    FOREIGN KEY (author_id)
    REFERENCES authors(id)
    ON DELETE RESTRICT
);

INSERT INTO authors (name, country)
VALUES
('R.K. Narayan', 'India'),
('J.K. Rowling', 'United Kingdom');

INSERT INTO books (title, published_year, isbn, author_id)
VALUES
('Malgudi Days', 1943, 'ISBN001', 1),
('The Guide', 1958, 'ISBN002', 1),
('Harry Potter', 1997, 'ISBN003', 2);

INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Invalid Book', 2020, 'ISBN004', 999);

DELETE FROM authors
WHERE id = 1;

SELECT * FROM authors;

SELECT * FROM books;

SELECT
    books.id,
    books.title,
    authors.name AS author_name
FROM books
INNER JOIN authors
ON books.author_id = authors.id;
