
USE library_db;

INSERT INTO books
(book_id, title, author, isbn, published_year, available_copies)
VALUES
(4, 'Web Development', 'Peter Jones', '9780000000004', 2023, 6),
(5, 'Database Design', 'Mary Taylor', '9780000000005', 2020, 2);


INSERT INTO members
(member_id, name, email)
VALUES
(5, 'Rahul Das', 'rahul@example.com');


INSERT INTO loans
(loan_id, book_id, member_id, loan_date, due_date, return_date)
VALUES
(3, 3, 3, '2026-11-01', '2026-11-15', '2026-11-12'),
(4, 4, 4, '2026-12-03', '2026-12-17', NULL),
(5, 5, 5, '2026-10-01', '2026-10-15', '2026-10-14');

SELECT * FROM books;
SELECT * FROM members;
SELECT * FROM loans;
