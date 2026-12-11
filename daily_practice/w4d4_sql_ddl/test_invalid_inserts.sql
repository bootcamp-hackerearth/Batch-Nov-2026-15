USE library_db;

-- Test 1: UNIQUE constraint violation (duplicate ISBN -> expects Error 1062)
INSERT INTO books (isbn, title, author, published_year, total_copies, available_copies)
VALUES ('978-0132350884', 'Duplicate Clean Code', 'Robert C. Martin', 2008, 2, 2);

-- Test 2: CHECK constraint violation (negative available_copies -> expects Error 3819)
INSERT INTO books (isbn, title, author, published_year, total_copies, available_copies)
VALUES ('978-0134685991', 'Effective Java', 'Joshua Bloch', 2018, 4, -2);

-- Test 3: FOREIGN KEY constraint violation (non-existent member_id -> expects Error 1452)
INSERT INTO loans (book_id, member_id, loan_date, due_date)
VALUES (1, 999, '2026-12-11', '2026-12-25');
