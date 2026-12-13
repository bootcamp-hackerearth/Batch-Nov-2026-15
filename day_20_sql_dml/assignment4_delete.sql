
USE library_practice;

-- TASK 2: DELETE AND FOREIGN KEYS

-- 1. DELETE A SMALL SET FROM A PRACTICE COPY

DROP TABLE IF EXISTS practice_delete_copy;

-- Copy the original table structure, including its primary key
CREATE TABLE practice_delete_copy LIKE books;

-- Copy all book records
INSERT INTO practice_delete_copy
SELECT * FROM books;

-- SELECT BEFORE DELETE
SELECT id, title, published_year
FROM practice_delete_copy
WHERE id = 9;


-- DELETE
DELETE FROM practice_delete_copy
WHERE id = 9;

-- SELECT AFTER DELETE
SELECT id, title, published_year
FROM practice_delete_copy
WHERE id = 9;

SELECT COUNT(*) AS remaining_rows
FROM practice_delete_copy;


-- 2. ATTEMPT TO DELETE A PARENT AUTHOR

-- SELECT BEFORE DELETE
SELECT id, name, country
FROM authors
WHERE id = 1;


-- Check child records
SELECT id, title, author_id
FROM books
WHERE author_id = 1;


-- Attempt to delete the parent author
DELETE FROM authors
WHERE id = 1;

-- Foreign key RESTRICT prevents deleting the referenced author.
