# W5D2 – SQL Joins & Subqueries (MC-22)

## Key Summary (5 Points)
1. **INNER JOIN:** Combines rows from two or more tables only when the `ON` join condition matches in both tables (for example, matching `loans.book_id = books.book_id` and `loans.member_id = members.member_id`).
2. **LEFT JOIN & Anti-Joins:** Returns all rows from the left table and matching rows from the right table, filling unmatched right columns with `NULL`. Filtering `WHERE right.pk IS NULL` finds orphan or inactive records (such as members with zero loans).
3. **RIGHT JOIN:** Returns all rows from the right table and matching rows from the left table—logically symmetric to `LEFT JOIN` with table order reversed.
4. **Subqueries (`IN`, `EXISTS`, Scalar):** A query nested inside `SELECT`, `FROM`, or `WHERE`. Scalar subqueries compare against a single aggregate value (`total_copies > (SELECT AVG(total_copies) FROM books)`), while correlated `NOT EXISTS` subqueries test row-by-row existence without materializing duplicate rows.
5. **Application in MFG-CP-03:** In `MFG-CP-03`, multi-table joins link `genealogy_link` to `lot`, `production_order`, `serial`, and `shipment_line` so forward and backward trace queries resolve raw material origins and impacted customer shipments (`F-06`, `R-05`).
