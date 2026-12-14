# S2-T13: SQL DML, Queries & Transactions — Study Notes

* **Project:** MFG-CP-03 (Production Traceability & Lot Genealogy)
* **Day / Ref:** W4D5 (MC-20, Day 20) — `day20-sql-dml-transactions` / `feature/seed-queries`
* **Date:** 14-12-2026

---

## 1. Core Concept in 5 Simple Points

1. **What SQL DML Is:** DML (**Data Manipulation Language**) is the set of SQL commands (`INSERT`, `SELECT`, `UPDATE`, `DELETE`) used to add, read, modify, and remove the actual data rows inside the tables created with DDL.
2. **Reading & Filtering Data:** `SELECT` with `WHERE`, `ORDER BY`, `LIMIT`, and `OFFSET` lets MySQL filter, sort, and paginate data directly inside the database—replacing manual Python list comprehensions and list slicing.
3. **Writing & Updating Safely (`SELECT`-First Habit):** `UPDATE` and `DELETE` without a `WHERE` clause affect *every* row in a table silently with no built-in undo. Always run a `SELECT` with the exact same `WHERE` clause first to confirm target rows before changing or deleting them.
4. **Live Constraint Enforcement:** Every `INSERT`, `UPDATE`, and `DELETE` is checked live against table constraints (`UNIQUE`, `CHECK`, `FOREIGN KEY`). Foreign keys either block (`ON DELETE RESTRICT`) or propagate (`ON DELETE CASCADE`) deletions automatically.
5. **Transactions Protect Multi-Step Changes:** A transaction groups multiple SQL statements (`START TRANSACTION`, `COMMIT`, `ROLLBACK`) into one all-or-nothing unit so partial failures never leave the database in a broken state.

---

## 2. Key Terms & SQL Building Blocks

| Term / Feature | What It Does |
| :--- | :--- |
| `INSERT INTO table (cols) VALUES (...)` | Adds one or multiple rows in a single round trip; naming columns explicitly prevents silent bugs. |
| `INSERT INTO ... SELECT ...` | Copies rows from one table into another directly inside SQL. |
| `SELECT` / `AS` / `DISTINCT` | Retrieves specific columns, aliases output names or computed expressions, and collapses duplicate rows. |
| `WHERE` (`BETWEEN`, `IN`, `LIKE`, `IS NULL`) | Filters rows precisely; `NULL` must always be checked with `IS NULL` / `IS NOT NULL` (never `= NULL`). |
| `ORDER BY` / `LIMIT` / `OFFSET` | Sorts results (`ASC`/`DESC`) and paginates them (`OFFSET = (page - 1) * per_page`). |
| `UPDATE ... SET ... WHERE ...` | Modifies existing rows (maps to `PUT`/`PATCH` in REST APIs). |
| `DELETE FROM ... WHERE ...` | Removes matching rows row-by-row (filterable and logged, unlike `TRUNCATE TABLE`). |
| `START TRANSACTION` / `COMMIT` / `ROLLBACK` | Runs multi-step updates atomically—either all changes save (`COMMIT`) or all undo (`ROLLBACK`). |

---

## 3. Practical Application in MFG-CP-03

In **MFG-CP-03**, SQL DML and transactions power daily shop-floor operations like querying available inventory and recording material consumption:

* **Querying & Paginating Available Lots (Filter $\to$ Sort $\to$ Page):**
```sql
SELECT lot_id, item_id, lot_number, quantity, status
FROM lot
WHERE status = 'available' AND quantity > 0
ORDER BY received_at DESC, lot_id ASC
LIMIT 10 OFFSET 0;
```
* **Updating Lot Status Safely (QA Hold):**
```sql
-- Step 1: Confirm the exact lot first
SELECT lot_id, lot_number, status FROM lot WHERE lot_id = 'LOT-101';

-- Step 2: Apply the update with the identical WHERE clause
UPDATE lot SET status = 'hold' WHERE lot_id = 'LOT-101';
```
* **Why Transactions Matter Here:** When a production order consumes 25 kg from `LOT-101`, we must both **insert** a row into `consumption` *and* **update** `lot.quantity` (`quantity = quantity - 25`). Wrapping both statements in a transaction guarantees that if the update fails (e.g., `CHECK (quantity >= 0)` triggers), the consumption record is rolled back so inventory never goes out of sync.

---

## 4. Key Doubts & Clarifications

* **Why does `WHERE column = NULL` return 0 rows even when `NULL` values exist?**
  * In SQL, `NULL` means "unknown", and unknown is never equal to anything—not even another `NULL`. Always use `IS NULL` or `IS NOT NULL`.
* **Why must `LIMIT` and `OFFSET` always be paired with `ORDER BY`?**