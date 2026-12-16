USE library_db;

-- 1. Scalar subquery in WHERE: books with total_copies above average
SELECT
    book_id,
    title,
    author,
    total_copies
FROM books
WHERE total_copies > (
    SELECT AVG(total_copies)
    FROM books
)
ORDER BY total_copies DESC, book_id ASC;

-- 2. IN subquery: members who currently have an unreturned loan
SELECT
    member_id,
    full_name,
    email
FROM members
WHERE member_id IN (
    SELECT member_id
    FROM loans
    WHERE return_date IS NULL
)
ORDER BY member_id ASC;

-- 3. Correlated EXISTS: members with at least one loan on record
SELECT
    m.member_id,
    m.full_name,
    m.status
FROM members m
WHERE EXISTS (
    SELECT 1
    FROM loans l
    WHERE l.member_id = m.member_id
)
ORDER BY m.member_id ASC;

-- 4. Correlated NOT EXISTS: books that have never been loaned
SELECT
    b.book_id,
    b.title,
    b.author
FROM books b
WHERE NOT EXISTS (
    SELECT 1
    FROM loans l
    WHERE l.book_id = b.book_id
)
ORDER BY b.book_id ASC;

-- 5. Correlated comparison: books with above-average copies for their own author
SELECT
    b.book_id,
    b.title,
    b.author,
    b.total_copies
FROM books b
WHERE b.total_copies >= (
    SELECT AVG(b2.total_copies)
    FROM books b2
    WHERE b2.author = b.author
)
ORDER BY b.author ASC, b.total_copies DESC;

-- 6. Scalar subquery in SELECT: member list with loan count
SELECT
    m.member_id,
    m.full_name,
    (
        SELECT COUNT(*)
        FROM loans l
        WHERE l.member_id = m.member_id
    ) AS total_loans
FROM members m
ORDER BY total_loans DESC, m.member_id ASC;

-- 7. Derived table in FROM: authors whose total inventory exceeds 2 copies
SELECT
    author_summary.author,
    author_summary.book_count,
    author_summary.total_copies
FROM (
    SELECT
        author,
        COUNT(*) AS book_count,
        SUM(total_copies) AS total_copies
    FROM books
    GROUP BY author
) AS author_summary
WHERE author_summary.total_copies > 2
ORDER BY author_summary.total_copies DESC;