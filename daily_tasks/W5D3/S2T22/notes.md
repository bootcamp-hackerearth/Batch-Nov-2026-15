# S2-T22: Subqueries & Correlated Subqueries — Study Notes

* **Project:** MFG-CP-03 (Production Traceability & Lot Genealogy)
* **Day / Ref:** W5D3 (MC-23, Day 23) — `day23-subqueries` / `feature/subquery-queries`
* **Date:** 16-12-2026

---

## 1. Core Concept in 5 Simple Points

1. **What a Subquery Is:** A `SELECT` query nested inside another SQL statement (`WHERE`, `FROM`, or `SELECT`) so you can use one query's result to filter or compute another.
2. **Independent (Non-Correlated) Subquery:** Runs **once** on its own, returns a value or list (e.g., an average quantity or a set of IDs), and passes that result to the outer query.
3. **Correlated Subquery:** References a column from the **outer query**, so it evaluates once per outer row (e.g., comparing each lot's quantity against the average quantity for *its own* `item_id`).
4. **`IN` vs. `EXISTS`:** `IN` checks whether a value matches any item in a subquery's list; `EXISTS` checks whether a correlated subquery returns at least one row and stops as soon as it finds the first match.
5. **Derived Tables (Subquery in `FROM`):** Wraps a subquery in `FROM (...) AS alias` to treat an aggregated or filtered result set like a temporary table.

---

## 2. Key Terms & SQL Building Blocks

| Pattern / Operator | What It Does |
| :--- | :--- |
| Scalar Subquery | Returns a single value (1 row, 1 column); used with `=`, `>`, `<`, or inside `SELECT`. |
| `IN` / `NOT IN` | Matches a column against a list of values returned by a subquery. |
| `EXISTS` / `NOT EXISTS` | Returns `TRUE` if the correlated subquery finds any matching row; safer than `NOT IN` when `NULL`s exist. |
| Correlated Subquery | Inner query depends on an outer-table alias (e.g., `WHERE h.lot_id = l.lot_id`). |
| Derived Table | Subquery placed in the `FROM` clause with a mandatory alias (`FROM (...) AS summary`). |

---

## 3. Practical Application in MFG-CP-03

* **Independent Subquery — Lots with above-average quantity:**
```sql
SELECT lot_id, lot_number, quantity
FROM lot
WHERE quantity > (SELECT AVG(quantity) FROM lot)
ORDER BY quantity DESC;
```

* **Correlated Subquery (`EXISTS`) — Lots that currently have an active quality hold:**
```sql
SELECT l.lot_id, l.lot_number, l.status
FROM lot l
WHERE EXISTS (
    SELECT 1
    FROM hold h
    WHERE h.lot_id = l.lot_id
      AND h.released_at IS NULL
);
```

* **Correlated Subquery — Lots with quantity above their own item's average:**
```sql
SELECT l.lot_id, l.item_id, l.lot_number, l.quantity
FROM lot l
WHERE l.quantity > (
    SELECT AVG(l2.quantity)
    FROM lot l2
    WHERE l2.item_id = l.item_id
);
```

---

## 4. Key Doubts & Clarifications

* **Why can `NOT IN` return zero rows unexpectedly?**
  * If the subquery returns even a single `NULL` value, `col NOT IN (1, 2, NULL)` evaluates to `UNKNOWN` for every row. Use `NOT EXISTS` or add `WHERE col IS NOT NULL` inside the subquery.
* **When should I use a `JOIN` instead of a correlated subquery?**
  * Use `JOIN` when you need columns from both tables or want better performance on large datasets; use `EXISTS` / subqueries when you only need to filter outer rows without duplicating rows from one-to-many matches.