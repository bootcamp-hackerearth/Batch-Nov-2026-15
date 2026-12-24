# SQL – Subqueries & Correlated Subqueries

## 1. What is a Subquery?

- A subquery is a query written inside another SQL query.
- It is also called an inner query or nested query.
- The outer query uses the result returned by the inner query.
- A subquery is usually enclosed in parentheses.

**Example:**

Find books priced above the overall average price.

```sql
SELECT *
FROM books
WHERE price > (
    SELECT AVG(price)
    FROM books
);
```

**My understanding:** First, the inner query calculates the average price. Then, the outer query finds books priced above that average.

## 2. Types of Subqueries

### A. Scalar Subquery

- Returns exactly one value (one row and one column).
- Commonly used with comparison operators like `>`, `<`, `=`.
- Can be used in SELECT, WHERE and other expressions.

```sql
SELECT title, price
FROM books
WHERE price > (
    SELECT AVG(price)
    FROM books
);
```

### B. Multiple-row Subquery (IN)

- Returns multiple values in a single column.
- Commonly used with the IN operator.
- Checks whether a value matches any value returned by the subquery.

```sql
SELECT title
FROM books
WHERE author_id IN (
    SELECT author_id
    FROM authors
    WHERE country = 'India'
);
```

### C. Subquery in SELECT List

- A subquery can be used as a computed column.
- Useful for displaying an aggregate value alongside individual records.

```sql
SELECT
    title,
    price,
    (SELECT AVG(price) FROM books) AS average_price
FROM books;
```

### D. Derived Table

- A subquery written inside the FROM clause.
- Its result behaves like a temporary table for that query.
- It must have an alias in MySQL.

```sql
SELECT b.title, avg_data.average_price
FROM books b
JOIN (
    SELECT AVG(price) AS average_price
    FROM books
) AS avg_data;
```

## 3. What is a Correlated Subquery?

- A correlated subquery depends on the outer query.
- It references a column from the outer query.
- Conceptually, it is evaluated for each row considered by the outer query.
- Unlike an independent subquery, it cannot be evaluated without the outer query's current row.

**Example:** Find books priced above the average price of books by the same author.

```sql
SELECT b1.title, b1.price, b1.author_id
FROM books b1
WHERE b1.price > (
    SELECT AVG(b2.price)
    FROM books b2
    WHERE b2.author_id = b1.author_id
);
```

**My understanding:**

1. The outer query selects a book.
2. The inner query finds the average price for that book's author.
3. The outer query compares the book's price with that average.
4. The process considers other books and repeats the comparison.

## 4. Subquery vs Correlated Subquery

| Subquery | Correlated Subquery |
|---|---|
| Independent of outer query | Depends on outer query |
| Can execute independently | Needs outer query context |
| Usually evaluated independently | Conceptually evaluated per outer row |
| Does not reference outer columns | References outer query columns |

## 5. Important SQL Operators

| Operator | Meaning |
|---|---|
| IN | Matches any value in a list |
| NOT IN | Does not match any value in a list |
| EXISTS | Checks whether rows exist |
| NOT EXISTS | Checks whether no rows exist |
| ANY | Compares with at least one returned value |
| ALL | Compares with every returned value |
| AVG() | Calculates average |
| COUNT() | Counts rows |

## 6. EXISTS and NOT EXISTS

**EXISTS:** Checks whether a subquery returns at least one row.

```sql
SELECT m.name
FROM members m
WHERE EXISTS (
    SELECT 1
    FROM loans l
    WHERE l.member_id = m.member_id
);
```

**NOT EXISTS:** Finds records without a matching record in another table.

```sql
SELECT m.name
FROM members m
WHERE NOT EXISTS (
    SELECT 1
    FROM loans l
    WHERE l.member_id = m.member_id
);
```

## 7. Important Points to Remember

1. A subquery is written inside another query.
2. Scalar subqueries return one value.
3. IN is useful when a subquery returns multiple values.
4. A derived table is written in the FROM clause and requires an alias.
5. Correlated subqueries refer to columns from the outer query.
6. EXISTS checks whether matching records exist.
7. Use meaningful aliases to distinguish outer and inner queries.
8. A correlated subquery is not automatically slower; the optimizer