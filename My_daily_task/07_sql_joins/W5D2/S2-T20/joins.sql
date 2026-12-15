USE library_db;


-- INNER JOIN

SELECT
    l.loan_id,
    m.member_id,
    m.name AS member_name,
    b.book_id,
    b.title AS book_title,
    b.author,
    l.loan_date,
    l.due_date,
    l.return_date
FROM loans l
INNER JOIN members m
    ON l.member_id = m.member_id
INNER JOIN books b
    ON l.book_id = b.book_id;


-- LEFT JOIN


SELECT
    m.member_id,
    m.name AS member_name
FROM members m
LEFT JOIN loans l
    ON m.member_id = l.member_id
WHERE l.loan_id IS NULL;


-- SELF JOIN

SELECT
    b1.book_id,
    b1.title AS book1,
    b2.book_id,
    b2.title AS book2,
    b1.author
FROM books b1
INNER JOIN books b2
    ON b1.author = b2.author
WHERE b1.book_id < b2.book_id;



-- MULTI-TABLE JOIN REPORT

SELECT
    m.member_id,
    m.name AS member_name,
    b.book_id,
    b.title AS book_title,
    b.author,
    b.isbn,
    b.published_year,
    l.loan_id,
    l.loan_date,
    l.due_date,
    l.return_date
FROM members m
INNER JOIN loans l
    ON m.member_id = l.member_id
INNER JOIN books b
    ON l.book_id = b.book_id;
