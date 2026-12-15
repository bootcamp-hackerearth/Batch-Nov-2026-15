USE library_db;

-- 1. Insert a valid book
INSERT INTO books
(title, author, isbn, price, total_copies)
VALUES
('Python Basics', 'John Smith', 'ISBN001', 450, 10);

-- 2. Insert a valid member
INSERT INTO members
(name, email, phone, joined_date)
VALUES
('Amith', 'amith@example.com', '9876543210', CURDATE());

-- 3. Insert a valid loan
INSERT INTO loans
(book_id, member_id, loan_date, due_date)
VALUES
(1, 1, '2026-12-15', '2026-12-25');
SELECT * FROM books;
SELECT * FROM members;
SELECT * FROM loans;
INSERT INTO books
(title, author, isbn, price, total_copies)
VALUES
('Java Basics', 'David', 'ISBN001', 300, 5);
INSERT INTO books
(title, author, isbn, price, total_copies)
VALUES
('SQL Basics', 'David', 'ISBN002', -100, 5);
INSERT INTO books
(title, author, isbn, price, total_copies)
VALUES
('Database Basics', 'David', 'ISBN003', 200, -5);
INSERT INTO loans
(book_id, member_id, loan_date, due_date)
VALUES
(1, 1, '2026-12-25', '2026-12-15');
INSERT INTO members
(name, email, phone, joined_date)
VALUES
('David', 'amith@example.com', '9876543211', CURDATE());