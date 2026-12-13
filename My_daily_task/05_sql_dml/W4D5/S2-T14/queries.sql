
USE library_db;

-- 1. Display all books
SELECT * FROM books;

-- 2. Display all members
SELECT * FROM members;

-- 3. Display all loan records
SELECT * FROM loans;

-- 4. Find books published after 2020
SELECT * FROM books
WHERE published_year > 2020;

-- 5. Find books with more than 3 available copies
SELECT * FROM books
WHERE available_copies > 3;

-- 6. Find a member using their email
SELECT * FROM members
WHERE email = 'arun@example.com';

-- 7. Display books in alphabetical order
SELECT * FROM books
ORDER BY title ASC;

-- 8. Display currently active loans
SELECT * FROM loans
WHERE return_date IS NULL;

-- 9. Display loan details with book and member names
SELECT
    l.loan_id,
    b.title,
    m.name AS member_name,
    l.loan_date,
    l.due_date,
    l.return_date
FROM loans l
JOIN books b ON l.book_id = b.book_id
JOIN members m ON l.member_id = m.member_id;

-- 10. Count the number of loans for each book
SELECT
    b.book_id,
    b.title,
    COUNT(l.loan_id) AS total_loans
FROM books b
LEFT JOIN loans l ON b.book_id = l.book_id
GROUP BY b.book_id, b.title
ORDER BY total_loans DESC;
