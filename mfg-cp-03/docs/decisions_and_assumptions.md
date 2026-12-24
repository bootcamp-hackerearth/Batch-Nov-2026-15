# Conflicts and assumptions

## Conflicts found between the four files

| # | Conflict | Resolution |
|---|---|---|
| C1 | **Technology stack.** TDD section 3 lists Java 21/Spring Boot, PostgreSQL, React. The Sprint backlog (the plan the trainee is graded on) uses Python core modules + pytest (S1), Flask + MySQL + SQLAlchemy (S2), HTML/Bootstrap/JS (S3), Flask/Jinja client (S4). | Followed the **backlog**: Python. The TDD's Java/React stack is not used. |
| C2 | **Scope.** The request asks for frontend, backend, database and auth. The backlog puts Sprint 1 at "core Python module or CLI", with the API/DB in Sprint 2, UI in Sprint 3-4 and login in Sprint 4. | Built only Sprint 1 (core modules, in-memory store, tests). Later-sprint work was not started. |
| C3 | **DATABASE_URL default.** S1-T09 says use TDD section 19 defaults (`postgresql://localhost/traceability`); Sprint 2 builds MySQL tables. | Kept the TDD default as instructed. It is unused in Sprint 1; change it in `.env` when Sprint 2 starts. |
| C4 | **T-06 wording** ("Lot C also used in PO2 with serial S9 not shipped; recall of lot A excludes S9 and C3") does not say how A, C, C3 relate. | Modelled as: PO1 used lots A and C (serials shipped to C1, C2); PO2 used only C (S9 unshipped, S10 shipped to C3). Recall of A excludes S9, S10 and C3. |
| C5 | **F-07 in_stock_qty.** TDD sums quantity of reached lots with status `available`. That would add kg of components to pieces of finished goods and ignore held/released stock (a recalled lot is normally put on hold). | `in_stock_qty` = remaining quantity of reached lots of the recalled item(s) that are not consumed (available, released or hold). Other reached stock (e.g. finished-goods lots) is listed in `in_stock_lots`; unshipped serials in `serials_in_stock`. |

## Assumptions

1. **Per-order granularity (R-05).** Consumption is recorded per order, so every serial of an order that consumed a lot is treated as affected.
2. **Parent after a split/merge** ends at quantity 0 and status `consumed`; its history is kept in the link rows.
3. **Lot statuses:** `released` lots are usable like `available`. Hold is allowed from available or released, is idempotent, and is refused for consumed lots. Quantity reaching zero (by consumption or shipment) sets `consumed`.
4. **Split rules:** at least 2 parts, each > 0; children inherit item, unit, supplier, supplier lot and receipt date; default child number `<parent>-<n>`. Merge: at least 2 lots, same item, supplier and unit; new number `MRG-<id>` unless given; merged supplier lot kept only if all sources agree. Held lots cannot be split or merged (extension of R-02).
5. **Finished-goods lots and production orders** need creation functions (`production/orders.py`) even though Sprint 2's 10 endpoints do not expose them; they are dependencies of F-05/F-06.
6. **R-04 corrections.** The TDD table has no reason column, so `genealogy_link` gets two nullable fields, `reason` and `corrects_link_id`. Original rows are never edited, so traces after a correction include both rows (over-inclusive, safe for recalls).
7. **Shipment rules:** a serial ships once; scrapped serials cannot ship; a serial can ship only if its order has recorded lot consumption (F-05 "linked to its order and lots"); lot lines reduce lot quantity; all lines are validated before anything changes.
8. **Status codes:** unknown order/lot/serial/number = 404; duplicate lot number/serial/shipment id and bad values = 422; held lot or invalid state = 409.
9. **Serial format:** product code length = `SERIAL_PREFIX_LENGTH`, characters A-Z/0-9; only its digits count in the check digit; date must be a real calendar date. The serial's product code is not required to equal `item_id`.
10. **Recall by lot number** matches every lot with that number (R-03 allows the same number for different items/suppliers).
11. **Depth/timeout.** Exceeding `RECALL_MAX_DEPTH` raises an error instead of returning a pruned result; exceeding `TRACE_TIMEOUT_SECONDS` raises a timeout error (R-07).
12. **Legacy records with no lot data** (BRD risk): a backward trace flags such orders in `untracked_production_orders`. A formal cut-off date policy is not implemented (no functional requirement).

## Open questions for the quality team

- Should finished serials made from a lot that is *later* put on hold be blocked from shipping? R-02 only mentions the lot itself, so Sprint 1 does not block them.
- Is per-order granularity acceptable for recall scope, or must consumption be recorded per serial in a later sprint?
