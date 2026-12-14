# S2-T10: SQL DDL (Databases, Tables & Constraints) — Study Notes

* **Project:** MFG-CP-03 (Production Traceability & Lot Genealogy)
* **Day / Ref:** W4D4 (Day 19) — `day19-sql-ddl` / `feature/schema`
* **Date:** 14-12-2026

---

## 1. Core Concept in 4 Simple Points

1. **What SQL DDL Is:** DDL (**Data Definition Language**) is the set of SQL commands (`CREATE`, `ALTER`, `DROP`, `TRUNCATE`) used to define and modify the *structure* of a database—databases, tables, columns, and rules—rather than the data rows inside them.
2. **Data Types Enforce Shape:** Every column must declare a strict data type (e.g., `INT`, `VARCHAR(64)`, `DECIMAL(12, 3)`, `DATETIME`) so the database rejects mismatched values and stores data efficiently.
3. **Keys Connect Tables Together:** A **Primary Key (`PRIMARY KEY`)** uniquely identifies every row in a table, while a **Foreign Key (`FOREIGN KEY`)** links a row in one table to a valid row in another table, preventing orphan records.
4. **Constraints Protect Data Integrity:** Rules like `NOT NULL`, `UNIQUE`, `CHECK`, and `DEFAULT` act as a safety net directly inside MySQL—even if a bug slips past Python/Flask, the database itself refuses invalid data.

---

## 2. Key Terms & SQL DDL Building Blocks

| Term / Feature | What It Does |
| :--- | :--- |
| `CREATE DATABASE` / `USE` | Creates a new database schema and selects it as the active database. |
| `CREATE TABLE` | Defines a new table with its column names, data types, and constraints. |
| `ALTER TABLE` / `DROP TABLE` | Modifies an existing table's structure (add/modify columns) or deletes the table completely. |
| `PRIMARY KEY` | Uniquely identifies each row; automatically enforces `NOT NULL` and `UNIQUE`. |
| `FOREIGN KEY ... REFERENCES` | Links a column to a `PRIMARY KEY` in another table (referential integrity). |
| `UNIQUE` | Ensures no two rows have the same value (or combination of values) in the specified column(s). |
| `CHECK (condition)` | Rejects any `INSERT` or `UPDATE` that violates a boolean condition (e.g., `quantity >= 0`). |
| `NOT NULL` & `DEFAULT` | `NOT NULL` makes a column mandatory; `DEFAULT` supplies a fallback value if none is provided. |

---

## 3. Practical Application in MFG-CP-03

In **MFG-CP-03**, we move from Sprint 1's in-memory Python classes to a relational MySQL schema where business rules are enforced at the database level:

* **Primary & Foreign Keys:** `lot.lot_id` and `production_order.po_id` are Primary Keys. A `consumption` table uses `FOREIGN KEY (lot_id)` and `FOREIGN KEY (po_id)` so you can never log material consumption for a lot or production order that does not exist.
* **Composite `UNIQUE` Constraint (Rule R-03):** `UNIQUE (item_id, supplier_id, lot_number)` guarantees the same supplier cannot register duplicate lot numbers for the same item.
* **`CHECK` Constraints (Rule R-01):**
  * `CHECK (quantity >= 0)` prevents negative inventory quantities.
  * `CHECK (status IN ('available', 'hold', 'released', 'consumed'))` blocks invalid lot statuses.
* **Exact Precision:** Using `DECIMAL(12, 3)` instead of `FLOAT` avoids floating-point rounding errors when splitting or merging lot quantities.

---

## 4. Key Doubts & Clarifications

* **Why enforce `CHECK` and `UNIQUE` in MySQL if we already validate in Flask?**
  * Defense in depth. Flask validation gives users friendly `422`/`409` JSON error messages, while MySQL constraints guarantee that direct SQL scripts, migrations, or concurrent API requests can never corrupt the database.
* **Why does table creation (and `DROP TABLE`) order matter?**
  * A child table with a `FOREIGN KEY` cannot be created until its parent table exists. Likewise, when dropping tables, you must drop child tables (e.g., `loans` or `consumption`) *before* parent tables (e.g., `books` or `lot`).
* **What is the difference between `DELETE` and `DROP`?**
  * `DELETE` (DML) removes rows inside a table while keeping the table structure intact. `DROP` (DDL) deletes the entire table and its structure permanently.