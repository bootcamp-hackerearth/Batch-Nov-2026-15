
USE library_practice;

START TRANSACTION;

-- Insert first book
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('The Guide', 1958, 'SAVE-001', 1);

SAVEPOINT sp1;

-- Insert second book
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('Malgudi Days', 1943, 'SAVE-002', 1);

SAVEPOINT sp2;

-- Third insert with duplicate ISBN (deliberate failure)
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('The White Tiger', 2008, 'SAVE-002', 1);

-- Recover to after second book
ROLLBACK TO SAVEPOINT sp2;

-- Retry third insert with corrected ISBN
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('The White Tiger', 2008, 'SAVE-003', 1);

COMMIT;

-- Verify all three books
SELECT * FROM books
WHERE isbn IN ('SAVE-001', 'SAVE-002', 'SAVE-003');
