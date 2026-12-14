# SQL Joins and Aggregation

## Assignment 1: INNER JOIN
- Joined `authors` and `books` using INNER JOIN.
- Created a `reviews` table with a foreign key referencing books.
- Inserted sample review records.
- Performed a three-table JOIN: authors → books → reviews.
- Compared JOIN row count with the total book count.

## Assignment 2: LEFT JOIN
- Used LEFT JOIN to display all books, including books without reviews.
- Used `IS NULL` to identify books with zero reviews.
- Practised RIGHT JOIN and its equivalent LEFT JOIN.
- Compared INNER JOIN and LEFT JOIN results.

## Assignment 3: SELF JOIN
- Added a self-referencing `mentor_id` foreign key to authors.
- Assigned mentor relationships using UPDATE.
- Joined the authors table with itself using aliases.
- Practised handling authors without mentors using LEFT JOIN.
- Explored table alias errors.

## Assignment 4: Aggregation, GROUP BY and HAVING
- Practised COUNT, SUM, AVG, MIN and MAX.
- Compared COUNT(*) and COUNT(rating) with NULL values.
- Grouped books by author using GROUP BY.
- Used HAVING to filter authors based on book count.
- Combined WHERE, GROUP BY, HAVING and ORDER BY.