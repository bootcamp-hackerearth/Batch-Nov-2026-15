USE library_practice;

-- 1. Sort books by published year DESC and title ASC
SELECT id, title, published_year
FROM books
ORDER BY published_year DESC, title ASC;


-- 2. Pagination: per_page = 2

-- Page 1: LIMIT 2 OFFSET 0
SELECT id, title, published_year
FROM books
ORDER BY id ASC
LIMIT 2 OFFSET 0;

-- Page 2: LIMIT 2 OFFSET 2
SELECT id, title, published_year
FROM books
ORDER BY id ASC
LIMIT 2 OFFSET 2;

-- Page 3: LIMIT 2 OFFSET 4
SELECT id, title, published_year
FROM books
ORDER BY id ASC
LIMIT 2 OFFSET 4;


-- 3. Filtering + Sorting + Pagination

SELECT id, title, published_year
FROM books
WHERE published_year > 2015
ORDER BY published_year DESC
LIMIT 3 OFFSET 0;