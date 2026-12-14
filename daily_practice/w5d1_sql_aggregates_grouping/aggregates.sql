-- W5D1: SQL Aggregates & Grouping on library_db (S2-T17)
USE library_db;

-- Query 1: Overall library inventory summary (COUNT, SUM, AVG, MIN, MAX)
SELECT
    COUNT(*) AS total_titles,
    SUM(total_copies) AS total_physical_copies,
    SUM(available_copies) AS total_available_copies,
    ROUND(AVG(total_copies), 2) AS avg_copies_per_title,
    MIN(published_year) AS oldest_publication_year,
    MAX(published_year) AS newest_publication_year
FROM books;

-- Query 2: Copy counts and availability per author
SELECT
    author,
    COUNT(*) AS book_count,
    SUM(total_copies) AS total_copies,
    SUM(available_copies) AS available_copies,
    SUM(total_copies - available_copies) AS checked_out_copies
FROM books
GROUP BY author
ORDER BY total_copies DESC, author ASC;

-- Query 3: Member count grouped by membership_status
SELECT
    membership_status,
    COUNT(*) AS member_count
FROM members
GROUP BY membership_status
ORDER BY member_count DESC;

-- Query 4: Loan activity per member (active vs. returned counts)
SELECT
    member_id,
    COUNT(*) AS total_loans,
    SUM(CASE WHEN return_date IS NULL THEN 1 ELSE 0 END) AS active_loans,
    SUM(CASE WHEN return_date IS NOT NULL THEN 1 ELSE 0 END) AS returned_loans
FROM loans
GROUP BY member_id
ORDER BY total_loans DESC, member_id ASC;

-- Query 5: HAVING filter - members with 2 or more total loans
SELECT
    member_id,
    COUNT(*) AS loan_count,
    MIN(loan_date) AS first_loan_date,
    MAX(loan_date) AS latest_loan_date
FROM loans
GROUP BY member_id
HAVING COUNT(*) >= 2
ORDER BY loan_count DESC;

-- Query 6: Loan demand per book_id (filtering books borrowed at least twice)
SELECT
    book_id,
    COUNT(*) AS times_borrowed,
    SUM(CASE WHEN return_date IS NULL THEN 1 ELSE 0 END) AS currently_out
FROM loans
GROUP BY book_id
HAVING COUNT(*) >= 2
ORDER BY times_borrowed DESC;

-- Query 7: Average loan duration (in days) for returned books
SELECT
    COUNT(return_date) AS returned_count,
    ROUND(AVG(DATEDIFF(return_date, loan_date)), 2) AS avg_days_kept,
    MIN(DATEDIFF(return_date, loan_date)) AS min_days_kept,
    MAX(DATEDIFF(return_date, loan_date)) AS max_days_kept
FROM loans
WHERE return_date IS NOT NULL;
