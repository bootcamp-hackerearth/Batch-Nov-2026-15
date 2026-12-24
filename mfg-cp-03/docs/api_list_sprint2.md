# MFG-CP-03: Sprint 2 API Plan

**Project:** Production traceability & lot genealogy (Manufacturing / Shop Floor Execution)
**Sprint:** 2 (07-12-2026 to 18-12-2026)
**Sources:** User Story workbook (Sprint 2 Backlog), TDD section 14 (API Specification), TDD section 16 (State Machines)

Sprint 2 has 30 tasks (S2-T01 to S2-T30). Ten of them build the 10 REST endpoints. The Sprint 2 checkpoint is: *all 10 endpoints in TDD section 14 respond as documented; migrations run from empty.*

---

## 1. APIs to build

| # | Task ID | Date | Method & Path | Purpose | Request body | Success | Errors |
|---|---------|------|---------------|---------|--------------|---------|--------|
| 1 | **S2-T12** | 10-12-2026 | `POST /api/v1/lots` | Create a lot at goods receipt | `{item_id, lot_number, quantity, unit, supplier_id, supplier_lot_no}` | 201 `{lot_id}` | 422 duplicate lot_number for the same item and supplier |
| 2 | **S2-T12** | 10-12-2026 | `POST /api/v1/lots/{lot_id}/split` | Split a lot | `{parts:[{quantity}]}` | 201 `{child_lot_ids}` | 422 sum of parts ≠ parent quantity; 409 if lot is on hold |
| 3 | **S2-T15** | 11-12-2026 | `POST /api/v1/production-orders/{po_id}/consume` | Record consumption | `{lot_id, operation_seq, qty}` | 201 `{link_id}` | 409 lot on hold; 422 qty above available |
| 4 | **S2-T15** | 11-12-2026 | `POST /api/v1/serials` | Register a finished serial | `{serial_no, item_id, po_id}` | 201 `{serial_no}` | 422 invalid check digit (R-08) |
| 5 | **S2-T15** | 11-12-2026 | `POST /api/v1/shipments` | Create a shipment | `{ship_id, customer_id, lines}` | 201 `{ship_id}` | 409 if a line refers to a held lot |
| 6 | **S2-T18** | 14-12-2026 | `GET /api/v1/trace/backward?serial=` or `lot=` | Backward trace | serial or lot id | 200 `{lots[], production_orders[], depth}` | 404 |
| 7 | **S2-T18** | 14-12-2026 | `GET /api/v1/trace/forward?lot=` | Forward trace | lot id | 200 `{production_orders[], serials[], shipments[], customers[]}` | 404 |
| 8 | **S2-T21** | 15-12-2026 | `GET /api/v1/recall-scope?lot_number=` | Recall list | lot number | 200 `{serials, shipments, customers, in_stock_qty}` | 404 |
| 9 | **S2-T21** | 15-12-2026 | `POST /api/v1/lots/{lot_id}/hold` | Place a lot on hold | `{reason}` | 200 `{status: hold}` | 409 if already consumed |
| 10 | **S2-T24** | 16-12-2026 | `POST /api/v1/lots/{lot_id}/release` | Release a lot from hold | `{quality_approval_ref}` | 200 `{status: released}` | 422 approval reference missing |

### Endpoints by task

| Task ID | Date | Endpoints |
|---------|------|-----------|
| S2-T12 | 10-12-2026 | `POST /lots`, `POST /lots/{lot_id}/split` |
| S2-T15 | 11-12-2026 | `POST /production-orders/{po_id}/consume`, `POST /serials`, `POST /shipments` |
| S2-T18 | 14-12-2026 | `GET /trace/backward`, `GET /trace/forward` |
| S2-T21 | 15-12-2026 | `GET /recall-scope`, `POST /lots/{lot_id}/hold` |
| S2-T24 | 16-12-2026 | `POST /lots/{lot_id}/release` |

---

## 2. Supporting Sprint 2 tasks (no new endpoints)

| Task ID | Date | Work |
|---------|------|------|
| S2-T03 | 07-12-2026 | MySQL tables and SQLAlchemy models: `lot`, `production_order` |
| S2-T06 | 08-12-2026 | MySQL tables and SQLAlchemy models: `serial`, `genealogy_link` |
| S2-T09 | 09-12-2026 | MySQL tables and SQLAlchemy models: `shipment`, `shipment_line` |
| S2-T24 | 16-12-2026 | Automate acceptance tests T-01 (split sums), T-02 (invalid split) |
| S2-T27 | 17-12-2026 | Automate tests T-03 (consumption on hold), T-04 (backward trace), T-05 (forward trace), T-06 (recall scope), T-07 (bad check digit), T-08 (performance) |
| S2-T30 | 18-12-2026 | Flask-Migrate migrations for all tables; database URL and secret key in `.env`; export Postman collection; write API README. Includes External Review #2 (Viva + Project) |

The remaining Sprint 2 tasks (S2-T01, T02, T04, T05, T07, T08, T10, T11, T13, T14, T16, T17, T19, T20, T22, T23, T25, T26, T28, T29) are learning or guided-exercise tasks on Flask, SQL and SQLAlchemy. They build no project APIs.

---

## 3. Business rules that affect the APIs

| Rule | Description | Affects |
|------|-------------|---------|
| R-01 | Split quantities must sum exactly to the parent quantity; no negative quantities | Split |
| R-02 | Lots on hold are never consumed or shipped | Split, Consume, Shipments |
| R-03 | Lot number is unique per item and supplier | Create lot |
| R-04 | Genealogy is append only; corrections are new link rows with a reason, never edits | Consume, Split, Shipments |
| R-05 | Forward trace reaches every shipped serial that used the lot (no pruning) | Forward trace |
| R-06 | Recall scope includes only shipments containing serials or lots from the affected lot's forward trace | Recall scope |
| R-07 | Trace queries for 12 months of data complete in under 5 minutes | Backward trace, Forward trace |
| R-08 | Serial check digit must match F-02; a wrong check digit is rejected at registration | Serials |

### Lot status state machine (TDD section 16)

- `available` → `hold` on hold request
- `hold` → `released` on release with approval
- `available` → `consumed` when quantity reaches zero
- `hold` → `consumed` is **not allowed**

---

## 4. Implementation notes

- **Dependencies:** consume, shipments and hold all depend on the lot state rules. Build them together. Hold returns 409 if the lot is already consumed.
- **Check digit:** reuse the serial check digit function from Sprint 1 (S1-T24) in `POST /serials`.
- **Trace queries:** follow the algorithms in TDD section 15 (backward trace; forward trace and recall).
- **Performance:** test T-08 checks R-07. Index the genealogy link columns used by the trace queries.
- **Heavy days:** S2-T12, T15, T18 and T21 each bundle two or three endpoints.

---

## 5. Sprint 2 definition of done

- All 10 endpoints respond as documented in TDD section 14 (status codes and error cases).
- Tests T-01 to T-08 are automated in pytest or Postman and pass.
- Migrations run from an empty database.
- Database URL and secret key are in `.env`, with a committed `.env.example`.
- Postman collection is exported and the API README is written.
- Work is on the correct branch for each day (see the Branch Ref column in the User Story workbook).