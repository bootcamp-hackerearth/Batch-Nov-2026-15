# Subqueries & Correlated Subqueries – S2-T22

## 1. Subquery
A subquery is a SQL query written inside another SQL query. The inner query provides results that the outer query uses.

**Why is it used?**
- To break complex queries into smaller queries.
- To filter records based on another query's result.
- To retrieve related information from multiple tables.

## 2. Correlated Subquery
A correlated subquery is a query that depends on the outer query. It refers to a column from the outer query.

**Why is it used?**
- To check related records for each outer record.
- To filter records using conditions that depend on the current row.
- To check whether related records exist.

## 3. Important Keywords
- `IN`: Checks whether a value is present in a list of results.
- `EXISTS`: Checks whether a subquery returns rows.
- `NOT EXISTS`: Checks whether a subquery returns no rows.
- `ANY`: Compares with at least one result.
- `ALL`: Compares with every result.

## 4. Application in MFG-CP-03
Subqueries can help identify production orders associated with a particular material lot through genealogy records.

Correlated subqueries can help check whether each production order has an associated genealogy record.

## 5. Main Difference
A normal subquery can execute independently of the outer query. A correlated subquery depends on values from the outer query.

**Remember:** A subquery is a query inside another query. A correlated subquery refers to the outer query's current row.