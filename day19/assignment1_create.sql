CREATE DATABASE IF NOT EXISTS library_practice;
USE library_practice;

DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;

CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(80) NOT NULL
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL,
    isbn VARCHAR(20) NOT NULL,
    author_id INT NOT NULL,
    rating DECIMAL(4,2) DEFAULT NULL
);

/*
Type justifications:
1. books.title -> VARCHAR(200): Titles have a practical upper bound and are often
   indexed or sorted, avoiding the overhead of unbounded TEXT.
2. books.isbn -> VARCHAR(20): ISBN-13 with hyphens is 17 characters. VARCHAR
   preserves hyphens and leading zeros, which INT cannot.
*/

DESCRIBE authors;
DESCRIBE books;

/*
DESCRIBE outputs (paste actual CLI output after running):
authors: id (int, PRI, auto_increment), name (varchar(100)), country (varchar(80))
books: id (int, PRI, auto_increment), title (varchar(200)), published_year (int),
       isbn (varchar(20)), author_id (int), rating (decimal(4,2))
*/

INSERT INTO authors (name, country) VALUES
    ('Robert C. Martin', 'USA'),
    ('Arundhati Roy', 'India');

INSERT INTO books (title, published_year, isbn, author_id, rating) VALUES
    ('Clean Code', 2008, '978-0132350884', 1, 8.75),
    ('Clean Architecture', 2017, '978-0134494166', 1, 8.50),
    ('The God of Small Things', 1997, '978-0006550686', 2, 9.10);

SELECT * FROM authors;
SELECT * FROM books;

/*
Stretch (DECIMAL vs FLOAT):
FLOAT uses binary floating-point approximation and can introduce rounding errors
(e.g., 9.10000038). DECIMAL(4,2) stores exact base-10 digits for accurate ratings.

Reflection:
In MySQL 8.4 (strict mode), inserting a string longer than n into VARCHAR(n) raises
ERROR 1406 (22001): Data too long for column and rejects the row. Unlike Python,
where strings grow dynamically in memory, MySQL enforces the declared length at
the storage layer.
*/