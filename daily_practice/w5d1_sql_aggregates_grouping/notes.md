# W5D1 – SQL Aggregates & Grouping (MC-21)

## Key Summary (5 Points)
1. **Aggregate Functions:** `COUNT(*)`, `COUNT(col)`, `SUM()`, `AVG()`, `MIN()`, and `MAX()` collapse multiple rows into a single summary metric; `COUNT(col)` ignores `NULL` values whereas `COUNT(*)` counts all rows.
2. **GROUP BY Clause:** Partitions rows into buckets (such as by `author`, `membership_status`, or `member_id`) so aggregate functions compute one summary value per group. Under MySQL `ONLY_FULL_GROUP_BY`, every non-aggregated `SELECT` column must appear in `GROUP BY`.
3. **WHERE vs. HAVING:** `WHERE` filters individual rows *before* grouping occurs (and cannot use aggregate functions), whereas `HAVING` filters grouped results *after* `GROUP BY` and aggregation (for example, `HAVING COUNT(loan_id) >= 2`).
4. **Conditional Aggregation:** Combining `SUM(CASE WHEN condition THEN 1 ELSE 0 END)` inside a `GROUP BY` query calculates multiple status counts (active vs. returned vs. overdue loans) in a single table scan.
5. **Application in MFG-CP-03:** In `MFG-CP-03`, aggregate queries power inventory and recall metrics—computing total available stock per `item_id` (`SUM(quantity)`), counting impacted serials per shipment (`COUNT(serial_no)`), and summarizing consumed component quantities per `po_id`.
