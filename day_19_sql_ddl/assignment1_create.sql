CREATE DATABASE library_practice;

USE library_practice;

CREATE TABLE authors (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(50)
);

CREATE TABLE books (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    published_year YEAR,
    isbn VARCHAR(20),
    author_id INT
);

DESCRIBE authors;
DESCRIBE books;

INSERT INTO authors (name, country)
VALUES
('R.K. Narayan', 'India'),
('J.K. Rowling', 'United Kingdom');

INSERT INTO books (title, published_year, isbn, author_id)
VALUES
('Malgudi Days', 1943, '9788185986172', 1),
('The Guide', 1958, '9780143039648', 1),
('Harry Potter', 1997, '9780747532699', 2);


SELECT * FROM authors;
SELECT * FROM books;
