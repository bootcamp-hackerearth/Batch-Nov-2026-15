 

CREATE DATABASE IF NOT EXISTS library_practice;

USE library_practice;
 
CREATE TABLE authors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(50)
);
 
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year YEAR,
    isbn VARCHAR(20),
    author_id INT
); 
INSERT INTO authors (name, country)
VALUES
('J.K. Rowling', 'United Kingdom'),
('George Orwell', 'United Kingdom');
 
INSERT INTO books (title, published_year, isbn, author_id)
VALUES
('Harry Potter and the Philosopher''s Stone', 1997, '9780747532699', 1),
('Harry Potter and the Chamber of Secrets', 1998, '9780747538493', 1),
('1984', 1949, '9780451524935', 2);

 
SELECT * FROM authors;

 
SELECT * FROM books;
 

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
 

SELECT * FROM books; 
 