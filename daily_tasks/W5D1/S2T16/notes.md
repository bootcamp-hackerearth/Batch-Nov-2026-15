# S2-T16: SQL Aggregates & Grouping — Study Notes

* **Project:** MFG-CP-03 (Production Traceability & Lot Genealogy)
* **Day / Ref:** W5D1 (MC-21, Day 21) — `day21-sql-aggregates` / `feature/aggregate-queries`
* **Date:** 15-12-2026

---

## 1. Core Concept in 5 Simple Points

1. **What Aggregate Functions Do:** Functions like `COUNT`, `SUM`, `AVG`, `MIN`, and `MAX` collapse many rows into a single summary value (such as total stock or average yield).
2. **Grouping Rows with `GROUP BY`:** `GROUP BY` splits a table into buckets based on one or more columns so aggregate functions calculate one summary per group (e.g., total quantity per `status` or per `item_id`).
3. **`WHERE` vs. `HAVING`:** `WHERE` filters individual rows **before** grouping; `HAVING` filters grouped results **after** aggregation (e.g., `HAVING COUNT(*) > 1`).
4. **How `NULL` Affects Aggregates:** `COUNT(*)` counts every row including `NULL`s, whereas `COUNT(column)`, `SUM`, `AVG`, `MIN`, and `MAX` ignore `NULL` values automatically.
5. **Conditional Logic with `CASE`:** `CASE WHEN ... THEN ... ELSE ... END` classifies rows into custom labels (like `'returned'`, `'on_time'`, `'overdue'`) and pairs with `SUM(CASE ...)` to pivot counts into columns.

---

## 2. Key Terms & SQL Building Blocks

| Term / Feature | What It Does |
| :--- | :--- |
| `COUNT(*)` vs. `COUNT(col)` | Counts all rows vs. counts only rows where `col IS NOT NULL`. |
| `SUM()` / `AVG()` / `MIN()` / `MAX()` | Computes numeric totals, averages, and extremes across rows or groups. |
| `GROUP BY col1, col2` | Groups rows with identical values so aggregates run per bucket; every non-aggregated column in `SELECT` must appear in `GROUP BY`. |
| `HAVING condition` | Filters groups after `GROUP BY` runs (supports aggregate expressions like `HAVING SUM(quantity) > 100`). |
| `CASE WHEN ... END` | Inline if/else expression for labeling rows or running conditional `SUM` / `COUNT` aggregations. |

---

## 3. Practical Application in MFG-CP-03

In **MFG-CP-03**, aggregates and grouping power warehouse inventory summaries and production yield reporting:

* **Available Inventory Summary by Item & Status (`GROUP BY` + `HAVING`):**
```sql
SELECT
    item_id,
    status,
    COUNT(*) AS lot_count,
    SUM(quantity) AS total_qty
FROM lot
GROUP BY item_id, status
HAVING SUM(quantity) > 0
ORDER BY item_id ASC, status ASC;
```
* **Classifying Production Order Progress (`CASE`):**
```sql
SELECT
    po_id,
    qty_planned,
    qty_good,
    CASE
        WHEN finished_at IS NOT NULL THEN 'completed'
        WHEN qty_good > 0 THEN 'in_progress'
        ELSE 'not_started'
    END AS po_status
FROM production_order;
```

---

## 4. Key Doubts & Clarifications

* **Why can't I use `WHERE COUNT(*) > 1`?**
  * SQL evaluates `WHERE` before `GROUP BY`, so group counts do not exist yet. Always use `HAVING` for conditions on aggregate functions.
* **Why does MySQL throw an error when a `SELECT` column is missing from `GROUP BY`?**
  * With `ONLY_FULL_GROUP_BY` enabled (default in MySQL 8), every column in `SELECT` must either be inside an aggregate function or listed in `GROUP BY` so the output is unambiguous.