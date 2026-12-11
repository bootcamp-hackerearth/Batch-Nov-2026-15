-- W4D4: SQL DDL - Databases, Tables & Constraints (S2-T11)
DROP DATABASE IF EXISTS library_db;
CREATE DATABASE library_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE library_db;

-- 1. Books table (PRIMARY KEY, UNIQUE isbn, CHECK year & copy counts)
CREATE TABLE books (
    book_id INT AUTO_INCREMENT PRIMARY KEY,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    title VARCHAR(150) NOT NULL,
    author VARCHAR(100) NOT NULL,
    published_year INT NOT NULL,
    total_copies INT NOT NULL DEFAULT 1,
    available_copies INT NOT NULL DEFAULT 1,
    CONSTRAINT chk_books_year CHECK (published_year >= 1450 AND published_year <= 2100),
    CONSTRAINT chk_books_total_copies CHECK (total_copies >= 0),
    CONSTRAINT chk_books_available_copies CHECK (available_copies >= 0 AND available_copies <= total_copies)
);

-- 2. Members table (PRIMARY KEY, UNIQUE email, CHECK membership_status)
CREATE TABLE members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    phone VARCHAR(20),
    membership_status VARCHAR(20) NOT NULL DEFAULT 'active',
    joined_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_members_status CHECK (membership_status IN ('active', 'suspended', 'expired'))
);

-- 3. Loans table (PRIMARY KEY, FOREIGN KEYs to books & members, CHECK dates)
CREATE TABLE loans (
    loan_id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    loan_date DATE NOT NULL,
    due_date DATE NOT NULL,
    return_date DATE NULL,
    CONSTRAINT fk_loans_book FOREIGN KEY (book_id) REFERENCES books(book_id) ON DELETE RESTRICT,
    CONSTRAINT fk_loans_member FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE RESTRICT,
    CONSTRAINT chk_loans_due_date CHECK (due_date >= loan_date),
    CONSTRAINT chk_loans_return_date CHECK (return_date IS NULL OR return_date >= loan_date)
);

-- Valid seed rows to verify schema creation
INSERT INTO books (isbn, title, author, published_year, total_copies, available_copies)
VALUES
    ('978-0132350884', 'Clean Code', 'Robert C. Martin', 2008, 5, 5),
    ('978-0201616224', 'The Pragmatic Programmer', 'Andrew Hunt', 1999, 3, 3);

INSERT INTO members (full_name, email, phone, membership_status)
VALUES
    ('Rajnish Kumar', 'rajnish@ust.com', '9798669871', 'active'),
    ('Vethavarshini', 'vetha@ust.com', '9876543210', 'active');

INSERT INTO loans (book_id, member_id, loan_date, due_date)
VALUES
    (1, 1, '2026-12-10', '2026-12-24');

SHOW TABLES;
DESCRIBE books;
DESCRIBE members;
DESCRIBE loans;
