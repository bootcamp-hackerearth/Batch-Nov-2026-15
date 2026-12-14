DELETE FROM authors WHERE id = 1;

SELECT * FROM authors;
SELECT * FROM books;
-- ON DELETE RESTRICT:
-- Author deletion is blocked when books reference that author.
-- Existing books remain unchanged.
/*
REFLECTION:

RESTRICT is suitable for the library because authors should not
be deleted while their books exist.

In a trainee-submission system, deleting a trainee should not
automatically delete important submission records.
*/