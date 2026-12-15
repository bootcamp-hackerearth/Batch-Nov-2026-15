USE library_practice;
 

SELECT id, title, price
FROM books
WHERE id = 1;

UPDATE books
SET price = 500.00
WHERE id = 1;
 

SELECT id, title, price
FROM books
WHERE id = 1;

 

SELECT id, title, status, publisher
FROM books
WHERE id = 2;

UPDATE books
SET status = 'rated',
    publisher = 'Updated Publisher'
WHERE id = 2;
 
SELECT id, title, status, publisher
FROM books
WHERE id = 2;
 

SELECT id, title, status
FROM books
WHERE author_id = 1;

UPDATE books
SET status = 'reviewed'
WHERE author_id = 1;
 

SELECT id, title, status
FROM books
WHERE author_id = 1;

 

CREATE TABLE books_update_test LIKE books;

INSERT INTO books_update_test
SELECT * FROM books;
 

UPDATE books_update_test
SET status = 'test';

SELECT id, title, status
FROM books_update_test;

 

SELECT id, title, isbn
FROM books
WHERE isbn = 'D20-ISBN-005';

DELETE FROM books
WHERE isbn = 'D20-ISBN-005';
 

SELECT id, title, isbn
FROM books
WHERE isbn = 'D20-ISBN-005';

 

SELECT a.id, a.name, b.title
FROM authors AS a
INNER JOIN books AS b
ON a.id = b.author_id
WHERE a.name = 'Day20 Author One';

DELETE FROM authors
WHERE name = 'Day20 Author One';
 

SELECT a.id, a.name, b.title
FROM authors AS a
LEFT JOIN books AS b
ON a.id = b.author_id
WHERE a.name = 'Day20 Author One';

 
SELECT id, title, published_year, status
FROM books;

UPDATE books
SET status = CASE
    WHEN published_year < 2000 THEN 'classic'
    ELSE 'modern'
END; 

SELECT id, title, published_year, status
FROM books;

 