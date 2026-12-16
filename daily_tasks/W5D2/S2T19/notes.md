# S2-T19: SQL JOINs — Study Notes

* **Project:** MFG-CP-03 (Production Traceability & Lot Genealogy)
* **Day / Ref:** W5D2 (MC-22, Day 22) — `day22-sql-joins` / `feature/join-queries`
* **Date:** 15-12-2026

---

## 1. Core Concept in 5 Simple Points

1. **Why JOINs Exist:** Relational databases split data across normalized tables (e.g., `lot`, `hold`, `serial`, `production_order`) to avoid duplication; `JOIN` reconnects those tables at query time using matching keys (usually a Foreign Key $\to$ Primary Key).
2. **`INNER JOIN` (Matches Only):** Returns only rows that have a matching record in **both** tables. Unmatched rows from either side are excluded.
3. **`LEFT JOIN` (Keep Everything on the Left):** Returns **all** rows from the left table, plus matching rows from the right table. When no match exists on the right, those columns return `NULL` (ideal for finding missing/unlinked records or zero-count summaries).
4. **`SELF JOIN` (Table Joined to Itself):** Joins a table back to itself using two different aliases—essential for parent-child hierarchies like lot splits/merges in `genealogy_link`.
5. **Multi-Table JOINs & Table Aliases:** You can chain multiple `JOIN` clauses in one query (e.g., `shipment` $\to$ `shipment_line` $\to$ `serial` $\to$ `production_order`). Short aliases (`l`, `po`, `s`, `gl`) keep queries readable and prevent "ambiguous column" errors.

---

## 2. Key Terms & SQL Building Blocks

| Join Type / Clause | What It Does |
| :--- | :--- |
| `INNER JOIN ... ON` | Keeps only rows where the join condition matches in both tables. |
| `LEFT JOIN ... ON` | Keeps all rows from the left table; unmatched right-side columns become `NULL`. |
| `RIGHT JOIN ... ON` | Mirror of `LEFT JOIN` (keeps all rows from the right table); usually rewritten as `LEFT JOIN` for readability. |
| `SELF JOIN` | Joins a table to itself with two aliases (e.g., `lot p` and `lot c`) to relate rows within the same table. |
| `CROSS JOIN` | Produces a Cartesian product (every row of A paired with every row of B); rarely used without a filter. |
| `ON` vs. `WHERE` | `ON` defines how tables match during the join; `WHERE` filters the combined result afterward. |

---

## 3. Practical Application in MFG-CP-03

In **MFG-CP-03**, `JOIN`s connect raw material lots, quality holds, production orders, serials, and customer shipments for full traceability:

* **List All Lots with Any Active Quality Hold (`LEFT JOIN`):**
  Shows every lot—even those with no hold (`reason` will be `NULL`).
```sql
SELECT
    l.lot_id,
    l.lot_number,
    l.status,
    h.reason AS active_hold_reason,
    h.placed_at
FROM lot l
LEFT JOIN hold h
    ON l.lot_id = h.lot_id
    AND h.released_at IS NULL
ORDER BY l.lot_id ASC;
```

* **Trace Split Parent Lots to Their Child Lots (Multi-Table / `SELF JOIN` via `genealogy_link`):**
  Joins `lot` twice—once as `parent_lot` (`p`) and once as `child_lot` (`c`)—through `genealogy_link`.
```sql
SELECT
    gl.link_id,
    p.lot_number AS parent_lot,
    c.lot_number AS child_lot,
    gl.qty AS split_qty,
    gl.created_at
FROM genealogy_link gl
INNER JOIN lot p ON gl.parent_lot_id = p.lot_id
INNER JOIN lot c ON gl.child_lot_id = c.lot_id
WHERE gl.link_type = 'SPLIT';
```

---

## 4. Key Doubts & Clarifications

* **Why did my `LEFT JOIN` turn into an `INNER JOIN` when I filtered the right table in `WHERE`?**
  * Putting a condition like `WHERE h.released_at IS NULL` (or `h.status = 'active'`) can filter out the `NULL` rows produced by a `LEFT JOIN`. Put right-table filter conditions inside the `ON` clause (e.g., `ON l.lot_id = h.lot_id AND h.released_at IS NULL`) to preserve all left-table rows.
* **When do I get an "Column 'status' in field list is ambiguous" error?**
  * When two joined tables share a column name (like `lot.status` and `serial.status`). Always qualify shared column names with their table alias (`l.status`, `s.status`).