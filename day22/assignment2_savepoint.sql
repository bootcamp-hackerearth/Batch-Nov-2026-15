USE library_practice;

START TRANSACTION;

INSERT INTO books (title, published_year, isbn, author_id, price)
VALUES ('Savepoint Book One', 2024, 'D22-SAVE-001', 1, 300.00);

SAVEPOINT sp_after_book1;

INSERT INTO books (title, published_year, isbn, author_id, price)
VALUES ('Savepoint Book Two', 2025, 'D22-SAVE-002', 1, 400.00);

SAVEPOINT sp_after_book2;

INSERT INTO books (title, published_year, isbn, author_id, price)
VALUES ('Savepoint Book Three', 2026, 'D22-SAVE-002', 1, 500.00);

ROLLBACK TO SAVEPOINT sp_after_book2;

INSERT INTO books (title, published_year, isbn, author_id, price)
VALUES ('Savepoint Book Three', 2026, 'D22-SAVE-003', 1, 500.00);

SAVEPOINT sp_after_book3;

SELECT *
FROM books
WHERE isbn IN (
    'D22-SAVE-001',
    'D22-SAVE-002',
    'D22-SAVE-003'
);

COMMIT;

SELECT *
FROM books
WHERE isbn IN (
    'D22-SAVE-001',
    'D22-SAVE-002',
    'D22-SAVE-003'
);
