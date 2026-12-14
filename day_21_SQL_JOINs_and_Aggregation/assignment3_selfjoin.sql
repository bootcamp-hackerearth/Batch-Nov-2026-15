USE library_practice;

-- Add a self-referencing mentor_id column

ALTER TABLE authors
ADD COLUMN mentor_id INT NULL,
ADD CONSTRAINT fk_author_mentor
FOREIGN KEY (mentor_id)
REFERENCES authors(id)
ON DELETE SET NULL;


-- Assign mentor relationships
-- Check your actual author IDs before running these updates.

-- Author 2 is mentored by Author 1
UPDATE authors
SET mentor_id = 1
WHERE id = 2;

-- Author 3 is mentored by Author 1
UPDATE authors
SET mentor_id = 1
WHERE id = 3;



-- Intentionally run without aliases ambiguity error


SELECT
    authors.name AS author_name,
    authors.name AS mentor_name
FROM authors
INNER JOIN authors
    ON authors.mentor_id = authors.id;



-- Correct SELF JOIN using aliases

SELECT
    trainee.id AS author_id,
    trainee.name AS author_name,
    mentor.name AS mentor_name
FROM authors AS trainee
LEFT JOIN authors AS mentor
    ON trainee.mentor_id = mentor.id;
