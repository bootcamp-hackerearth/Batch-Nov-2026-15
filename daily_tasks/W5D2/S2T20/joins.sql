USE library_db;

-- 1. INNER JOIN: loans with member and book details
SELECT
    l.loan_id,
    m.member_id,
    m.full_name AS member_name,
    b.book_id,
    b.title AS book_title,
    b.author,
    l.loan_date,
    l.due_date,
    l.return_date
FROM loans l
INNER JOIN members m ON l.member_id = m.member_id
INNER JOIN books b ON l.book_id = b.book_id
ORDER BY l.loan_date DESC, l.loan_id ASC;

-- 2. LEFT JOIN: members without any loans
SELECT
    m.member_id,
    m.full_name,
    m.email,
    m.status
FROM members m
LEFT JOIN loans l ON m.member_id = l.member_id
WHERE l.loan_id IS NULL
ORDER BY m.member_id ASC;

-- 3. SELF JOIN: pairs of books by the same author
SELECT
    b1.author,
    b1.book_id AS first_book_id,
    b1.title AS first_book_title,
    b2.book_id AS second_book_id,
    b2.title AS second_book_title
FROM books b1
INNER JOIN books b2
    ON b1.author = b2.author
    AND b1.book_id < b2.book_id
ORDER BY b1.author ASC, b1.book_id ASC;

-- 4. Four-table report (members, loans, books, fines)
CREATE TABLE IF NOT EXISTS fines (
    fine_id   INT AUTO_INCREMENT PRIMARY KEY,
    loan_id   INT NOT NULL,
    amount    DECIMAL(8, 2) NOT NULL DEFAULT 0.00,
    paid      BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT fk_fines_loan FOREIGN KEY (loan_id) REFERENCES loans (loan_id) ON DELETE CASCADE
);

INSERT INTO fines (loan_id, amount, paid)
SELECT l.loan_id, 5.00, FALSE
FROM loans l
WHERE l.return_date IS NULL
  AND NOT EXISTS (SELECT 1 FROM fines f WHERE f.loan_id = l.loan_id)
LIMIT 2;

SELECT
    l.loan_id,
    m.full_name AS member_name,
    m.status AS member_status,
    b.title AS book_title,
    b.author,
    l.loan_date,
    l.due_date,
    l.return_date,
    COALESCE(f.amount, 0.00) AS fine_amount,
    CASE
        WHEN f.fine_id IS NULL THEN 'no_fine'
        WHEN f.paid = TRUE THEN 'paid'
        ELSE 'unpaid'
    END AS fine_status
FROM loans l
INNER JOIN members m ON l.member_id = m.member_id
INNER JOIN books b ON l.book_id = b.book_id
LEFT JOIN fines f ON l.loan_id = f.loan_id
ORDER BY l.loan_id ASC;