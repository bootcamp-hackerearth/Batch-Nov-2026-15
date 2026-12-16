USE library_practice;

DROP TABLE IF EXISTS books;

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL CHECK (published_year BETWEEN 1450 AND 2100),
    isbn VARCHAR(20) NOT NULL UNIQUE,
    status VARCHAR(20) NOT NULL DEFAULT 'unrated',
    price DECIMAL(8,2) NOT NULL DEFAULT 0.00 CHECK (price >= 0),
    discount_price DECIMAL(8,2) DEFAULT NULL,
    author_id INT NOT NULL,
    CONSTRAINT chk_discount_less_than_price CHECK (
        discount_price IS NULL OR discount_price < price
    )
);

INSERT INTO books (title, published_year, isbn, price, discount_price, author_id)
VALUES ('Clean Code', 2008, '978-0132350884', 650.00, 550.00, 1);

-- Violation 1: UNIQUE (isbn)
-- INSERT INTO books (title, published_year, isbn, price, author_id)
-- VALUES ('Clean Code 2nd Ed', 2009, '978-0132350884', 700.00, 1);
-- ERROR 1062 (23000): Duplicate entry '978-0132350884' for key 'books.isbn'

-- Violation 2: NOT NULL (title)
-- INSERT INTO books (published_year, isbn, price, author_id)
-- VALUES (2020, '978-0135957059', 500.00, 1);
-- ERROR 1364 (HY000): Field 'title' doesn't have a default value

-- Violation 3: CHECK (published_year)
-- INSERT INTO books (title, published_year, isbn, price, author_id)
-- VALUES ('Ancient Scroll', 1200, '978-0000000001', 300.00, 1);
-- ERROR 3819 (HY000): Check constraint 'books_chk_1' is violated.

-- Violation 4: CHECK (price)
-- INSERT INTO books (title, published_year, isbn, price, author_id)
-- VALUES ('Freebie Error', 2022, '978-0000000002', -50.00, 1);
-- ERROR 3819 (HY000): Check constraint 'books_chk_2' is violated.

-- Stretch Violation: two-column CHECK (chk_discount_less_than_price)
-- INSERT INTO books (title, published_year, isbn, price, discount_price, author_id)
-- VALUES ('Bad Discount', 2023, '978-0000000003', 400.00, 450.00, 1);
-- ERROR 3819 (HY000): Check constraint 'chk_discount_less_than_price' is violated.

INSERT INTO books (title, published_year, isbn, price, author_id)
VALUES ('The Pragmatic Programmer', 1999, '978-0135957059', 720.00, 1);

SELECT id, title, published_year, isbn, status, price
FROM books
WHERE isbn = '978-0135957059';

/*
Reflection:
If a migration script, another service, or a manual CLI query writes directly to
MySQL, it bypasses Flask's Python validation—so the DB CHECK constraint still blocks
bad data. Meanwhile, Python validation is needed to return clean HTTP 400 errors
before hitting the database.
*/