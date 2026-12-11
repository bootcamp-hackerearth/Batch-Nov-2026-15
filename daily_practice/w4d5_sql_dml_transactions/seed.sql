-- W4D5: Seed Data for library_db (S2-T14)
USE library_db;

-- Reset existing rows cleanly so seed.sql can be re-run safely
DELETE FROM loans;
DELETE FROM books;
DELETE FROM members;
ALTER TABLE loans AUTO_INCREMENT = 1;
ALTER TABLE books AUTO_INCREMENT = 1;
ALTER TABLE members AUTO_INCREMENT = 1;

-- Insert 5 books
INSERT INTO books (isbn, title, author, published_year, total_copies, available_copies)
VALUES
    ('978-0132350884', 'Clean Code', 'Robert C. Martin', 2008, 5, 3),
    ('978-0201616224', 'The Pragmatic Programmer', 'Andrew Hunt', 1999, 3, 2),
    ('978-0134685991', 'Effective Java', 'Joshua Bloch', 2018, 4, 4),
    ('978-1491950357', 'Designing Data-Intensive Applications', 'Martin Kleppmann', 2017, 2, 0),
    ('978-0596007126', 'Head First Design Patterns', 'Eric Freeman', 2004, 6, 5);

-- Insert 5 members
INSERT INTO members (full_name, email, phone, membership_status)
VALUES
    ('Rajnish Kumar', 'rajnish@ust.com', '9798669871', 'active'),
    ('Vethavarshini', 'vetha@ust.com', '9876543210', 'active'),
    ('Amith Nair', 'amith@ust.com', '9876500001', 'active'),
    ('Arun Menon', 'arun@ust.com', '9876500002', 'suspended'),
    ('Faiz Ahmed', 'faiz@ust.com', '9876500003', 'expired');

-- Insert 7 loans (active, overdue, and returned)
INSERT INTO loans (book_id, member_id, loan_date, due_date, return_date)
VALUES
    (1, 1, '2026-12-01', '2026-12-15', NULL),
    (1, 2, '2026-11-20', '2026-12-04', NULL),
    (2, 3, '2026-12-05', '2026-12-19', NULL),
    (4, 1, '2026-11-25', '2026-12-09', NULL),
    (4, 2, '2026-12-02', '2026-12-16', NULL),
    (5, 3, '2026-11-10', '2026-11-24', '2026-11-22'),
    (3, 1, '2026-10-15', '2026-10-29', '2026-11-02');

SELECT 'books' AS table_name, COUNT(*) AS row_count FROM books
UNION ALL
SELECT 'members', COUNT(*) FROM members
UNION ALL
SELECT 'loans', COUNT(*) FROM loans;
