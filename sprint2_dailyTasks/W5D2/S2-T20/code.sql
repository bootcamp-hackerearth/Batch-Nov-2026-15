SHOW DATABASES;
USE library_db;
SHOW TABLES;
DESCRIBE books;
DESCRIBE members;
DESCRIBE loans;

USE library_db;

SELECT
    l.loan_id,
    m.member_id,
    m.name AS member_name,
    b.book_id,
    b.title AS book_title,
    l.loan_date,
    l.due_date,
    l.return_date
FROM loans l
INNER JOIN members m
    ON l.member_id = m.member_id
INNER JOIN books b
    ON l.book_id = b.book_id;
 
SELECT
    m.member_id,
    m.name,
    m.email
FROM members m
LEFT JOIN loans l
    ON m.member_id = l.member_id
WHERE l.loan_id IS NULL;

SELECT
    b1.title AS first_book,
    b2.title AS second_book,
    b1.author
FROM books b1
INNER JOIN books b2
    ON b1.author = b2.author
WHERE b1.book_id < b2.book_id;
USE library_db;

SHOW TABLES;
DESCRIBE books;
DESCRIBE members;
DESCRIBE loans;




   
