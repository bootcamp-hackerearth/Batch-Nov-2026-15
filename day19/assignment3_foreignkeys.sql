USE library_practice;

ALTER TABLE books
ADD CONSTRAINT fk_books_author
FOREIGN KEY (author_id) REFERENCES authors(id)
ON DELETE RESTRICT;

/*
ON DELETE justification:
Using RESTRICT prevents silently deleting cataloged books if someone tries to
remove an author. It forces an explicit decision to reassign or delete books first.
*/

-- Invalid author_id test:
-- INSERT INTO books (title, published_year, isbn, price, author_id)
-- VALUES ('Ghost Book', 2024, '978-9999999999', 499.00, 999);
-- ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails

-- Delete referenced author test:
-- DELETE FROM authors WHERE id = 1;
-- ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key constraint fails

SELECT * FROM authors WHERE id = 1;
SELECT id, title, author_id FROM books WHERE author_id = 1;

-- Stretch: self-referencing FK
DROP TABLE IF EXISTS mentors;

CREATE TABLE mentors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    mentor_id INT DEFAULT NULL,
    CONSTRAINT fk_mentors_self
        FOREIGN KEY (mentor_id) REFERENCES mentors(id)
        ON DELETE SET NULL
);

INSERT INTO mentors (name, mentor_id) VALUES ('Dr. Nair', NULL);
INSERT INTO mentors (name, mentor_id) VALUES ('Priya Menon', 1);
INSERT INTO mentors (name, mentor_id) VALUES ('Arjun Das', 2);

SELECT
    m.id,
    m.name AS mentee,
    sup.name AS mentored_by
FROM mentors AS m
LEFT JOIN mentors AS sup ON m.mentor_id = sup.id;

/*
Reflection:
No—for trainee -> submissions, ON DELETE CASCADE is the right choice because a
submission has no meaning without its trainee. For authors -> books, the books
still exist in the library catalog, so RESTRICT is safer.
*/