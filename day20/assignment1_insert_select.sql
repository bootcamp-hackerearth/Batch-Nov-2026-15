USE library_practice;

 

INSERT INTO authors (name, country)
VALUES ('Day20 Author One', 'India');

SET @author1 = LAST_INSERT_ID();

INSERT INTO authors (name, country)
VALUES ('Day20 Author Two', 'UK');

SET @author2 = LAST_INSERT_ID();

INSERT INTO authors (name, country)
VALUES ('Day20 Author Three', 'USA');

SET @author3 = LAST_INSERT_ID();

 

INSERT INTO books (title, published_year, isbn, author_id, status, publisher)
VALUES
('Day20 Book One', 2021, 'D20-ISBN-001', @author1, 'unrated', 'Publisher One'),
('Day20 Book Two', 2022, 'D20-ISBN-002', @author2, 'unrated', 'Publisher Two'),
('Day20 Book Three', 2019, 'D20-ISBN-003', @author3, 'unrated', 'Publisher One'),
('Day20 Book Four', 2023, 'D20-ISBN-004', @author1, 'unrated', 'Publisher Three'),
('Day20 Book Five', 2018, 'D20-ISBN-005', @author2, 'unrated', 'Publisher Two');

 

SELECT id, title, published_year, isbn, author_id
FROM books;

 

SELECT
    title,
    published_year,
    published_year > 2020 AS is_recent
FROM books;

 
SELECT DISTINCT publisher
FROM books;

 
CREATE TABLE books_shortlist LIKE books;

 

INSERT INTO books_shortlist
(id, title, published_year, isbn, author_id, status, publisher)
SELECT
    id, title, published_year, isbn, author_id, status, publisher
FROM books
WHERE published_year > 2020;
 

SELECT * FROM books_shortlist;
 