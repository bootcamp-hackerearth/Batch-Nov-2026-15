USE library_practice;

ALTER TABLE authors
ADD COLUMN mentor_id INT NULL;

ALTER TABLE authors
ADD FOREIGN KEY (mentor_id)
REFERENCES authors(id)
ON DELETE SET NULL;

UPDATE authors
SET mentor_id = (SELECT id FROM authors WHERE name = 'Agatha Christie')
WHERE name IN ('Paulo Coelho', 'Mark Twain');

UPDATE authors
SET mentor_id = (SELECT id FROM authors WHERE name = 'Paulo Coelho')
WHERE name = 'Mark Twain';

SELECT name, name
FROM authors
JOIN authors
ON mentor_id = id;

SELECT
    author.name AS author,
    mentor.name AS mentor
FROM authors AS author
LEFT JOIN authors AS mentor
ON author.mentor_id = mentor.id;

SELECT
    author.name AS author,
    mentor.name AS mentor,
    grand_mentor.name AS mentor_of_mentor
FROM authors AS author
LEFT JOIN authors AS mentor
ON author.mentor_id = mentor.id
LEFT JOIN authors AS grand_mentor
ON mentor.mentor_id = grand_mentor.id;
