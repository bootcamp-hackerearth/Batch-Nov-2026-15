USE library_practice;

START TRANSACTION;

INSERT INTO authors (name, country)
VALUES ('Day22 Test Author', 'India');

SET @new_author_id = LAST_INSERT_ID();

INSERT INTO books (title, published_year, isbn, author_id, price)
VALUES ('Day22 First Book', 2026, 'D22-TRANS-001', @new_author_id, 450.00);

SELECT * FROM authors
WHERE id = @new_author_id;

SELECT * FROM books
WHERE isbn = 'D22-TRANS-001';

COMMIT;

SELECT * FROM authors
WHERE name = 'Day22 Test Author';

SELECT * FROM books
WHERE isbn = 'D22-TRANS-001';


START TRANSACTION;

SELECT id, title, price
FROM books
WHERE id IN (1, 3, 5);

UPDATE books
SET price = price + 100
WHERE id IN (1, 3, 5);

SELECT id, title, price
FROM books
WHERE id IN (1, 3, 5);

ROLLBACK;

SELECT id, title, price
FROM books
WHERE id IN (1, 3, 5);
