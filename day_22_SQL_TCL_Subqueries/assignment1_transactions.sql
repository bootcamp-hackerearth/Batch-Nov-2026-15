
USE library_practice;

-- TASK 1: INSERT AUTHOR AND BOOK

START TRANSACTION;

-- Insert a new author
INSERT INTO authors (name, country)
VALUES ('Chitra Banerjee Divakaruni', 'India');

-- Get the newly generated author ID
SET @new_author_id = LAST_INSERT_ID();

-- Insert the author's first book
INSERT INTO books (title, published_year, isbn, author_id)
VALUES ('The Palace of Illusions', 2008, 'TXN-2026-001', @new_author_id);

-- Verify the inserted author
SELECT * FROM authors
WHERE id = @new_author_id;

-- Verify the inserted book
SELECT * FROM books
WHERE author_id = @new_author_id;


COMMIT;


-- TASK 2: UPDATE MULTIPLE ROWS AND ROLLBACK

-- Check original data BEFORE transaction
SELECT id, title
FROM books
WHERE author_id = 1
ORDER BY id;


START TRANSACTION;

-- Update multiple books belonging to author ID 1
UPDATE books
SET title = CONCAT(title, ' [TEST]')
WHERE author_id = 1;

-- Verify changes INSIDE the transaction
SELECT id, title
FROM books
WHERE author_id = 1
ORDER BY id;

-- Undo the changes
ROLLBACK;

-- Verify original data is restored AFTER rollback
SELECT id, title
FROM books
WHERE author_id = 1
ORDER BY id;
