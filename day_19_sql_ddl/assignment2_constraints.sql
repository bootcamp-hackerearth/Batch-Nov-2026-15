
CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;

DROP TABLE IF EXISTS books;

CREATE TABLE books (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL
        CHECK (published_year BETWEEN 1450 AND 2100),
    isbn VARCHAR(20) NOT NULL UNIQUE,
    author_id INT,
    status VARCHAR(20) DEFAULT 'unrated'
);

DESCRIBE books;

INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Malgudi Days', 1943, 'ISBN001', 1);


INSERT INTO books (title, published_year, isbn)
VALUES ('The Guide', 1958, 'ISBN001');


INSERT INTO books (published_year, isbn)
VALUES (1997, 'ISBN002');

INSERT INTO books (title, published_year, isbn)
VALUES ('Old Book', 1200, 'ISBN003');

INSERT INTO books (title, published_year)
VALUES ('Test Book', 2000);

INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Harry Potter', 1997, 'ISBN004', 2);

SELECT * FROM books;

SELECT title, status
FROM books
WHERE isbn = 'ISBN004';
