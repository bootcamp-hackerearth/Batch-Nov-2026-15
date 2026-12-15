USE library_practice;


-- TASK 1: Correlated subquery — books priced above THEIR OWN author's average
SELECT b_outer.id, b_outer.title, b_outer.price, b_outer.author_id
FROM books AS b_outer
WHERE b_outer.price > (
    SELECT AVG(b_inner.price)
    FROM books AS b_inner
    WHERE b_inner.author_id = b_outer.author_id
);

-- TASK 2: Equivalent derived-table JOIN (confirm identical row sets)
SELECT b.id, b.title, b.price, b.author_id
FROM books AS b
INNER JOIN (
    SELECT author_id, AVG(price) AS avg_price
    FROM books
    GROUP BY author_id
) AS aa ON b.author_id = aa.author_id
WHERE b.price > aa.avg_price;

-- TASK 3: Second correlated subquery — each author's most expensive book(s)
SELECT b_outer.id, b_outer.title, b_outer.price, b_outer.author_id
FROM books AS b_outer
WHERE b_outer.price = (
    SELECT MAX(b_inner.price)
    FROM books AS b_inner
    WHERE b_inner.author_id = b_outer.author_id
);

/*
Why this is correlated (not a plain scalar subquery):
The inner query references b_outer.author_id from the outer query. Instead of
finding one global maximum price across the whole table, it computes a different
MAX(price) for each outer row's specific author_id.
*/

-- STRETCH: Compare execution plans with EXPLAIN
EXPLAIN
SELECT b_outer.id, b_outer.title, b_outer.price, b_outer.author_id
FROM books AS b_outer
WHERE b_outer.price > (
    SELECT AVG(b_inner.price)
    FROM books AS b_inner
    WHERE b_inner.author_id = b_outer.author_id
);

EXPLAIN
SELECT b.id, b.title, b.price, b.author_id
FROM books AS b
INNER JOIN (
    SELECT author_id, AVG(price) AS avg_price
    FROM books
    GROUP BY author_id
) AS aa ON b.author_id = aa.author_id
WHERE b.price > aa.avg_price;

/*
Performance note (paste your EXPLAIN observations here):
- Correlated subquery shows DEPENDENT SUBQUERY in EXPLAIN, meaning the inner
  query is conceptually evaluated per outer row.
- Derived-table JOIN materializes the grouped averages once (DERIVED) and joins
  them back, which scales much better on large tables.
- On our small practice dataset, execution time is nearly identical (~0.00 sec),
  so the real speed advantage only shows up at larger row counts.
*/

-- REFLECTION (without using the word "correlated")
/*
The inner query in Task 1 cannot run once on its own to produce a single fixed
number because its WHERE clause depends on the author_id of whichever book row
the outer query is currently checking. As the outer query moves from one book
to the next, that author_id value changes, so the average price threshold must
be recalculated for that specific author rather than using one table-wide value.
*/