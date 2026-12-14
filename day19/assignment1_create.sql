-- Day 19 - Assignment 1
-- CREATE TABLE and Data Types
-- POD 15

CREATE DATABASE IF NOT EXISTS library_practice;

USE library_practice;

-- Create authors table
CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(50)
);

-- Create books table
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year YEAR,
    isbn VARCHAR(20),
    author_id INT
);
-- Insert two authors
INSERT INTO authors (name, country)
VALUES
('J.K. Rowling', 'United Kingdom'),
('George Orwell', 'United Kingdom');

-- Insert three books
INSERT INTO books (title, published_year, isbn, author_id)
VALUES
('Harry Potter and the Philosopher''s Stone', 1997, '9780747532699', 1),
('Harry Potter and the Chamber of Secrets', 1998, '9780747538493', 1),
('1984', 1949, '9780451524935', 2);

-- Display authors
SELECT * FROM authors;

-- Display books
SELECT * FROM books;

/*
DESCRIBE authors OUTPUT:

id       int           NO   PRI   auto_increment
name     varchar(100)  NO
country  varchar(50)   YES


DESCRIBE books OUTPUT:

id             int           NO   PRI   auto_increment
title          varchar(200)  NO
published_year year          YES
isbn           varchar(20)   YES
author_id      int           YES


INSERT AND SELECT OUTPUT:

Successfully inserted 2 authors and 3 books.

SELECT * FROM authors;
-- 2 rows returned.

SELECT * FROM books;
-- 3 rows returned.


REFLECTION:

1. What happens if a string is longer than VARCHAR(n) in MySQL?

MySQL may reject or truncate the value depending on the SQL mode.
In strict mode, it generally returns an error.

2. How is this different from Python?

Python strings can grow dynamically and do not require a fixed
maximum length. MySQL VARCHAR requires a defined maximum length.
*/