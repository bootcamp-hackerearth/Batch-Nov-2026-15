# W4D4 – SQL DDL: Databases, Tables & Constraints (MC-19)

## Key Summary (5 Points)
1. **DDL (Data Definition Language):** Commands such as `CREATE DATABASE`, `CREATE TABLE`, `ALTER TABLE`, and `DROP TABLE` define and modify database structure rather than row data.
2. **Primary & Foreign Keys:** `PRIMARY KEY` uniquely identifies every row in a table (`book_id`, `member_id`, `loan_id`), while `FOREIGN KEY` links child rows (`loans`) to valid parent records (`books`, `members`) and enforces referential integrity.
3. **UNIQUE Constraints:** Prevents duplicate values in business-key columns such as `books.isbn` and `members.email`, raising MySQL error `1062` on duplicate inserts.
4. **CHECK Constraints:** Enforces domain rules at the database level—for example, `available_copies >= 0 AND available_copies <= total_copies` and `due_date >= loan_date`, raising MySQL error `3819` when violated.
5. **Application in MFG-CP-03:** In `MFG-CP-03`, DDL constraints protect manufacturing traceability data: `UNIQUE(item_id, supplier_id, lot_number)` enforces rule `R-03`, `CHECK (quantity >= 0)` prevents negative lot balances (`R-01`), and foreign keys keep `genealogy_link` and `shipment_line` tied to real lots and serials.
