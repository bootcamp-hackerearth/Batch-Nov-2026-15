CREATE DATABASE IF NOT EXISTS library_db;

USE library_db;


-- 1. BOOKS TABLE

CREATE TABLE IF NOT EXISTS books (
    book_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    author VARCHAR(100) NOT NULL,
    isbn VARCHAR(20) NOT NULL UNIQUE,
    published_year INT,
    available_copies INT NOT NULL DEFAULT 1,

    CONSTRAINT chk_published_year
        CHECK (published_year IS NULL OR published_year > 0),

    CONSTRAINT chk_available_copies
        CHECK (available_copies >= 0)
);


-- 2. MEMBERS TABLE

CREATE TABLE IF NOT EXISTS members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    phone VARCHAR(15),

    CONSTRAINT chk_member_name
        CHECK (CHAR_LENGTH(TRIM(name)) > 0)
);


-- 3. LOANS TABLE

CREATE TABLE IF NOT EXISTS loans (
    loan_id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    loan_date DATE NOT NULL,
    due_date DATE NOT NULL,
    return_date DATE,

    CONSTRAINT fk_loan_book
        FOREIGN KEY (book_id)
        REFERENCES books(book_id),

    CONSTRAINT fk_loan_member
        FOREIGN KEY (member_id)
        REFERENCES members(member_id),

    CONSTRAINT chk_due_date
        CHECK (due_date >= loan_date),

    CONSTRAINT chk_return_date
        CHECK (return_date IS NULL OR return_date >= loan_date)
);


-- 4. INSERT VALID SAMPLE RECORDS

INSERT INTO books
(title, author, isbn, published_year, available_copies)
VALUES
('Harry Potter', 'J.K. Rowling', '9780001', 1997, 5),
('The Alchemist', 'Paulo Coelho', '9780002', 1988, 3),
('1984', 'George Orwell', '9780003', 1949, 4);


INSERT INTO members (name, email, phone)
VALUES
('Vetha', 'vetha@gmail.com', '9876543210'),
('Priya', 'priya@gmail.com', '9876543211');


INSERT INTO loans
(book_id, member_id, loan_date, due_date, return_date)
VALUES
(1, 1, '2026-12-01', '2026-12-15', NULL),
(2, 2, '2026-12-02', '2026-12-16', NULL);


-- 5. VERIFY TABLES AND DATA

SHOW TABLES;

DESCRIBE books;
DESCRIBE members;
DESCRIBE loans;

SELECT * FROM books;
SELECT * FROM members;
SELECT * FROM loans;
