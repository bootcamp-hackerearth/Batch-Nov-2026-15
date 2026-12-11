-- W4D5: 10 SELECT Queries on library_db (S2-T14)
USE library_db;

-- Query 1: List all books sorted newest to oldest
SELECT book_id, isbn, title, author, published_year, available_copies
FROM books
ORDER BY published_year DESC;

-- Query 2: Find books currently available to borrow
SELECT book_id, title, available_copies, total_copies
FROM books
WHERE available_copies > 0;

-- Query 3: Find books completely out of stock
SELECT book_id, isbn, title, author
FROM books
WHERE available_copies = 0;

-- Query 4: List all active library members alphabetically
SELECT member_id, full_name, email, phone
FROM members
WHERE membership_status = 'active'
ORDER BY full_name ASC;

-- Query 5: List members whose membership is suspended or expired
SELECT member_id, full_name, email, membership_status
FROM members
WHERE membership_status IN ('suspended', 'expired');

-- Query 6: Find books published between 2005 and 2020
SELECT title, author, published_year
FROM books
WHERE published_year BETWEEN 2005 AND 2020
ORDER BY published_year;

-- Query 7: Search books with 'Data' or 'Design' in the title
SELECT book_id, title, author
FROM books
WHERE title LIKE '%Data%' OR title LIKE '%Design%';

-- Query 8: List all currently active (unreturned) loans
SELECT loan_id, book_id, member_id, loan_date, due_date
FROM loans
WHERE return_date IS NULL
ORDER BY due_date ASC;

-- Query 9: List overdue unreturned loans (due_date before today)
SELECT loan_id, book_id, member_id, loan_date, due_date
FROM loans
WHERE return_date IS NULL AND due_date < CURDATE();

-- Query 10: Top 3 books with the most available copies
SELECT title, author, available_copies
FROM books
ORDER BY available_copies DESC, title ASC
LIMIT 3;
