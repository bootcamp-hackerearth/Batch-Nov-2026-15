
USE library_db;

-- 1. Display all books
SELECT * FROM books;

-- 2. Display all members
SELECT * FROM members;

-- 3. Display all loans
SELECT * FROM loans;

-- 4. Find books with price greater than 400
SELECT *
FROM books
WHERE price > 400;

-- 5. Display books in descending order of price
SELECT *
FROM books
ORDER BY price DESC;

-- 6. Count total books
SELECT COUNT(*) AS total_books
FROM books;

-- 7. Find average book price
SELECT AVG(price) AS average_price
FROM books;

-- 8. Display books with their loan details
SELECT b.title, l.loan_date, l.due_date
FROM books b
INNER JOIN loans l
ON b.book_id = l.book_id;

-- 9. Display member names and borrowed book titles
SELECT m.name, b.title
FROM members m
INNER JOIN loans l
ON m.member_id = l.member_id
INNER JOIN books b
ON l.book_id = b.book_id;

-- 10. Count loans for each member
SELECT m.name, COUNT(l.loan_id) AS total_loans
FROM members m
LEFT JOIN loans l
ON m.member_id = l.member_id
GROUP BY m.member_id, m.name;
