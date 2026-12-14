-- S2-T11: SQL DDL Guided Hands-on Lab (library_db)

CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;

-- Drop in reverse dependency order for clean re-runs
DROP TABLE IF EXISTS loans;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS members;

-- 1. Books Table
CREATE TABLE books (
    book_id          INT AUTO_INCREMENT PRIMARY KEY,
    isbn             VARCHAR(20) NOT NULL,
    title            VARCHAR(150) NOT NULL,
    author           VARCHAR(100) NOT NULL,
    total_copies     INT NOT NULL DEFAULT 1,
    available_copies INT NOT NULL DEFAULT 1,
    published_year   INT,

    CONSTRAINT uq_books_isbn UNIQUE (isbn),
    CONSTRAINT ck_books_total_positive CHECK (total_copies >= 1),
    CONSTRAINT ck_books_available_range CHECK (available_copies >= 0 AND available_copies <= total_copies),
    CONSTRAINT ck_books_year CHECK (published_year >= 1450)
);

-- 2. Members Table
CREATE TABLE members (
    member_id  INT AUTO_INCREMENT PRIMARY KEY,
    full_name  VARCHAR(100) NOT NULL,
    email      VARCHAR(120) NOT NULL,
    status     VARCHAR(20) NOT NULL DEFAULT 'active',
    joined_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_members_email UNIQUE (email),
    CONSTRAINT ck_members_status CHECK (status IN ('active', 'suspended'))
);

-- 3. Loans Table (links books and members via Foreign Keys)
CREATE TABLE loans (
    loan_id     INT AUTO_INCREMENT PRIMARY KEY,
    book_id     INT NOT NULL,
    member_id   INT NOT NULL,
    loan_date   DATE NOT NULL,
    due_date    DATE NOT NULL,
    return_date DATE NULL,

    CONSTRAINT fk_loans_book FOREIGN KEY (book_id) REFERENCES books(book_id),
    CONSTRAINT fk_loans_member FOREIGN KEY (member_id) REFERENCES members(member_id),
    CONSTRAINT ck_loans_due_after_loan CHECK (due_date >= loan_date),
    CONSTRAINT ck_loans_return_after_loan CHECK (return_date IS NULL OR return_date >= loan_date)
);