CREATE DATABASE IF NOT EXISTS library_practice;

USE library_practice;

INSERT INTO authors (name, country)
SELECT 'J.K. Rowling', 'United Kingdom'
WHERE NOT EXISTS (
    SELECT 1 FROM authors WHERE name = 'J.K. Rowling'
);

INSERT INTO authors (name, country)
SELECT 'George Orwell', 'United Kingdom'
WHERE NOT EXISTS (
    SELECT 1 FROM authors WHERE name = 'George Orwell'
);

INSERT INTO authors (name, country)
SELECT 'Robert Kiyosaki', 'United States'
WHERE NOT EXISTS (
    SELECT 1 FROM authors WHERE name = 'Robert Kiyosaki'
);

INSERT IGNORE INTO books (title, published_year, isbn, author_id)
VALUES
('Harry Potter and the Chamber of Secrets', 2023, 'ISBN1001',
    (SELECT MIN(id) FROM authors WHERE name = 'J.K. Rowling')),
('Animal Farm', 1945, 'ISBN1002',
    (SELECT MIN(id) FROM authors WHERE name = 'George Orwell')),
('Rich Dad Poor Dad', 2021, 'ISBN1003',
    (SELECT MIN(id) FROM authors WHERE name = 'Robert Kiyosaki')),
('1984', 1949, 'ISBN1004',
    (SELECT MIN(id) FROM authors WHERE name = 'George Orwell')),
('Harry Potter and the Prisoner of Azkaban', 2022, 'ISBN1005',
    (SELECT MIN(id) FROM authors WHERE name = 'J.K. Rowling'));

SELECT id, title, published_year, isbn, author_id
FROM books;

SELECT
    title,
    published_year,
    CASE
        WHEN published_year > 2020 THEN 'Yes'
        ELSE 'No'
    END AS is_recent
FROM books;

SELECT DISTINCT author_id
FROM books;

CREATE TABLE IF NOT EXISTS books_shortlist LIKE books;

DELETE FROM books_shortlist;

INSERT INTO books_shortlist
(title, published_year, isbn, author_id, status, publisher)
SELECT
    title,
    published_year,
    isbn,
    author_id,
    status,
    publisher
FROM books
WHERE published_year > 2020;

SELECT id, name, country
FROM authors;

SELECT id, title, published_year, isbn, author_id
FROM books;

SELECT id, title, published_year, isbn, author_id
FROM books_shortlist;