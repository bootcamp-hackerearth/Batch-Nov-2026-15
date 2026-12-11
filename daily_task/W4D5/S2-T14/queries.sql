
USE library_db;


SELECT * FROM books;


SELECT title, author, price
FROM books
WHERE price > 500;


SELECT title, price
FROM books
ORDER BY price ASC;


SELECT COUNT(*) AS total_books
FROM books;


SELECT SUM(price) AS total_book_value
FROM books;


SELECT AVG(price) AS average_price
FROM books;


SELECT COUNT(*) AS total_members
FROM members;


SELECT loans.loan_id, books.title, loans.loan_date
FROM loans
INNER JOIN books
ON loans.book_id = books.book_id;


SELECT loans.loan_id, members.name, loans.loan_date
FROM loans
INNER JOIN members
ON loans.member_id = members.member_id; 

SELECT
    loans.loan_id,
    books.title,
    members.name,
    loans.loan_date,
    loans.return_date
FROM loans
INNER JOIN books
    ON loans.book_id = books.book_id
INNER JOIN members
    ON loans.member_id = members.member_id;
