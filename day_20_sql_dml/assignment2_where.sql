USE library_practice;

-- 1. Comparison filter
SELECT id, title, published_year
FROM books
WHERE published_year > 2015;


-- 2. BETWEEN filter
SELECT id, title, published_year
FROM books
WHERE published_year BETWEEN 1940 AND 2023;


-- 3. IN filter
SELECT id, title, author_id
FROM books
WHERE author_id IN (1, 2, 4);


-- 4. LIKE filter
SELECT id, title, published_year
FROM books
WHERE title LIKE 'H%';


-- 5. IS NULL filter

-- Ensure at least one NULL publisher exists
UPDATE books
SET publisher = NULL
WHERE id = 1;

-- Incorrect NULL comparison
SELECT id, title, publisher
FROM books
WHERE publisher = NULL;


-- Correct NULL comparison
SELECT id, title, publisher
FROM books
WHERE publisher IS NULL;



-- 6. Combined AND / OR filter
SELECT id, title, published_year, author_id
FROM books
WHERE (published_year > 2000 AND author_id = 2)
   OR (published_year > 2000 AND author_id = 5);


-- Final verification
SELECT id, title, published_year, author_id, publisher
FROM books;