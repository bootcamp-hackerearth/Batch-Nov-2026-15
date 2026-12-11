# W4D5 – SQL DML, Queries & Transactions (MC-20)

## Key Summary (5 Points)
1. **DML (Data Manipulation Language):** `INSERT`, `UPDATE`, and `DELETE` add, modify, and remove table rows while obeying all `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, and `CHECK` constraints defined in DDL.
2. **SELECT Queries & Filtering:** `SELECT` with `WHERE`, `IN`, `BETWEEN`, `LIKE`, `IS NULL`, `ORDER BY`, and `LIMIT` retrieves and sorts targeted subsets of rows without mutating data.
3. **ACID Transactions:** Wrapping multiple dependent statements inside `START TRANSACTION` ... `COMMIT` guarantees atomicity—either every step succeeds together or none of them take effect.
4. **ROLLBACK on Failure:** If any statement inside a transaction fails (for example, a foreign-key or check-constraint error), issuing `ROLLBACK` undoes earlier uncommitted changes and leaves the database consistent.
5. **Application in MFG-CP-03:** In `MFG-CP-03`, multi-table shop-floor operations—such as `POST /api/v1/lots/{lot_id}/split` (deducting parent lot quantity and inserting child lots + `genealogy_link` rows) and `POST /api/v1/production-orders/{po_id}/consume`—must run inside a single database transaction so partial writes never corrupt lot balances.
