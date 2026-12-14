# W5D3 – SQL Indexes, Views & Query Optimization (MC-23)

## Key Summary (5 Points)
1. **B-Tree Indexes (`CREATE INDEX`):** Speed up `WHERE`, `JOIN`, and `ORDER BY` lookups from full table scans (`type = ALL`) to logarithmic index lookups (`type = ref` or `range`), at the cost of extra disk space and slightly slower `INSERT`/`UPDATE`/`DELETE`.
2. **Composite Indexes & Leftmost Prefix Rule:** An index on `(member_id, return_date)` accelerates queries filtering on `member_id` alone or both `member_id` and `return_date`, but cannot be used if a query filters only on `return_date`.
3. **Query Execution Plans (`EXPLAIN`):** Inspecting `EXPLAIN SELECT ...` reveals `type` (scan strategy), `key` (chosen index), and `rows` (estimated rows scanned) so slow queries can be tuned before production load.
4. **SQL Views (`CREATE OR REPLACE VIEW`):** A stored virtual table defined by a `SELECT` query that encapsulates complex multi-table joins and aggregations, simplifying reporting queries and restricting column exposure.
5. **Application in MFG-CP-03:** In `MFG-CP-03`, indexes on `genealogy_link(parent_lot_id, child_lot_id, po_id)` keep recursive backward/forward trace and recall scope queries fast as genealogy trees grow, while views summarize active lot stock by `item_id` and `status`.
