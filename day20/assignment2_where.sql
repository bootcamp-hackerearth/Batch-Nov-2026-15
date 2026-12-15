USE library_practice;
 

SELECT id, title, published_year
FROM books
WHERE published_year > 2015;

 

SELECT id, title, published_year
FROM books
WHERE published_year BETWEEN 2018 AND 2023;

 

SELECT id, title, author_id
FROM books
WHERE author_id IN (1, 2, 3);

 

SELECT id, title
FROM books
WHERE title LIKE 'D%';

 

SELECT id, title, publisher
FROM books
WHERE publisher = NULL;
 

SELECT id, title, publisher
FROM books
WHERE publisher IS NULL;

 

SELECT id, title, published_year, author_id
FROM books
WHERE
    (published_year > 2015 AND author_id = 1)
    OR
    (published_year > 2020 AND author_id = 2);
 

SELECT id, title, published_year, author_id
FROM books
WHERE
    published_year BETWEEN 2018 AND 2024
    AND author_id IN (1, 2, 3)
    AND title LIKE 'D%';

 