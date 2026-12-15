
USE library_db;

-- Insert additional books
INSERT INTO books (title, author, isbn, price, total_copies)
VALUES
('Java Programming', 'James Gosling', 'ISBN002', 550, 8),
('SQL Fundamentals', 'Mike Smith', 'ISBN003', 350, 12),
('Data Structures', 'Robert Lafore', 'ISBN004', 600, 6);

-- Insert additional members
INSERT INTO members (name, email, phone, joined_date)
VALUES
('Rahul', 'rahul@example.com', '9876543211', CURDATE()),
('Priya', 'priya@example.com', '9876543212', CURDATE());

-- Insert loans using book ISBN and member email
INSERT INTO loans (book_id, member_id, loan_date, due_date)
SELECT b.book_id, m.member_id, '2026-12-15', '2026-12-25'
FROM books b, members m
WHERE b.isbn = 'ISBN002'
AND m.email = 'rahul@example.com';

INSERT INTO loans (book_id, member_id, loan_date, due_date)
SELECT b.book_id, m.member_id, '2026-12-15', '2026-12-28'
FROM books b, members m
WHERE b.isbn = 'ISBN003'
AND m.email = 'priya@example.com';

INSERT INTO loans (book_id, member_id, loan_date, due_date)
SELECT b.book_id, m.member_id, '2026-12-15', '2026-12-30'
FROM books b, members m
WHERE b.isbn = 'ISBN004'
AND m.email = 'rahul@example.com';

-- Verify inserted data
SELECT * FROM books;
SELECT * FROM members;
SELECT * FROM loans;
