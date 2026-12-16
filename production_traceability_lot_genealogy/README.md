# MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. Project Overview

MFG-CP-03 is a production traceability and lot genealogy system designed for manufacturing shop floor execution.

The system maintains links between raw material lots, production orders, finished goods, serial numbers, and customer shipments.

## 2. Problem Statement

When a quality issue is discovered in a manufactured product, teams may spend days identifying which component lots were used in the affected products and where those products were shipped.

Incomplete or disconnected production records make traceability difficult and can result in unnecessarily large product recalls.

This project addresses the problem by maintaining accurate lot and serial genealogy records and providing forward and backward traceability.

## 3. Project Objectives

- Trace finished products back to their component lots.
- Trace component lots forward to affected finished products and customers.
- Maintain production consumption and shipment records.
- Generate recall scope reports containing affected products and shipments.
- Support lot hold and release operations.

## 4. Main Features & Business Rules

| Feature | Description |
|---|---|
| F-01 | Lot master & production orders |
| F-02 | Serial number management & check-digit validation |
| F-03 | Production consumption |
| F-04 | Lot splits and merges |
| F-05 | Shipment management (serialized & lot-tracked) |
| F-06 | Forward and backward traceability |
| F-07 | Recall scope & available in-stock calculation |
| F-08 | Lot hold and release |

### Enforced Business Rules (`R-01` – `R-08`)

- **R-01:** Split quantities sum to parent quantity; no negative quantities.
- **R-02:** Lots on `hold` are never consumed, split, merged, or shipped.
- **R-03:** `lot_number` is unique per `(item_id, supplier_id)`.
- **R-04:** Genealogy links are append-only (`GenealogyLedger`); corrections add a new `CORRECTION` link row with a non-empty `reason`.
- **R-05:** Forward trace traverses every downstream serial and shipment without silent pruning.
- **R-06:** Recall scope excludes unaffected lots, serials, shipments, and customers.
- **R-07:** Trace queries enforce `TRACE_TIMEOUT_SECONDS` (300s) SLA threshold.
- **R-08:** Serial check digit is mandatory and validated at registration.

## 5. Project Structure

```text
production_traceability_lot_genealogy/
├── api/
│   ├── __init__.py
│   └── routes/
│       ├── health.py
│       ├── holds.py
│       ├── lots.py
│       ├── production_orders.py
│       ├── serials.py
│       ├── shipments.py
│       └── trace.py
├── db/
│   ├── models.py
│   ├── schema.sql
│   ├── seed.sql
│   ├── queries.sql
│   ├── aggregates.sql
│   ├── joins.sql
│   └── subqueries.sql
├── migrations/
│   ├── env.py
│   └── versions/
├── traceability/
│   ├── data/synthetic_generator.py
│   ├── holds/hold.py
│   ├── lots/{lot.py, lot_operations.py}
│   ├── production/{consumption.py, production_order.py}
│   ├── serials/{check_digit.py, serial.py}
│   ├── shipments/{shipment.py, shipment_line.py}
│   └── trace/{backward.py, forward.py, genealogy_link.py, recall.py}
├── tests/
├── cli.py
├── config.py
├── .env.example
├── requirements.txt
└── postman_collection.json
```

## 6. Setup, Migrations & Running

1. Copy `.env.example` to `.env` and set `DATABASE_URL` and `SECRET_KEY`.
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Apply database migrations:
   ```powershell
   flask --app api:create_app db upgrade
   ```
4. Start the Flask API server:
   ```powershell
   flask --app api:create_app run --debug
   ```
5. Run the interactive CLI demo:
   ```powershell
   python cli.py
   ```
6. Run the automated test suite (63 tests covering `T-01`–`T-08`):
   ```powershell
   python -m pytest -v
   ```

## 7. API Endpoints (TDD Section 14)

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Service health & MySQL connectivity check |
| `POST` | `/api/v1/lots` | Create a lot at goods receipt |
| `POST` | `/api/v1/lots/{lot_id}/split` | Split a lot into child lots |
| `POST` | `/api/v1/lots/{lot_id}/hold` | Place a lot on quality hold |
| `POST` | `/api/v1/lots/{lot_id}/release` | Release a lot from hold (`quality_approval_ref` required) |
| `POST` | `/api/v1/production-orders/{po_id}/consume` | Record lot consumption on a production order |
| `POST` | `/api/v1/serials` | Register a finished serial (check-digit validated) |
| `POST` | `/api/v1/shipments` | Create a customer shipment (blocks held lots) |
| `GET` | `/api/v1/trace/backward?serial=\|lot=` | Backward trace to source lots and production orders |
| `GET` | `/api/v1/trace/forward?lot=` | Forward trace to POs, serials, shipments, and customers |
| `GET` | `/api/v1/recall-scope?lot_number=` | Recall scope report and remaining available in-stock qty |

## 8. Key Design Decisions

- **Genealogy Storage:** Relational MySQL tables (`genealogy_link`) with indexed `parent_lot_id`, `child_lot_id`, `po_id`, and `serial_no` columns for ACID integrity and fast BFS traversal.
- **Serial Format & Check Digit:** `PRODUCT-YYYYMMDD-NNNNNN-C`, where `C = sum(digits) mod 10`, validated at registration (`R-08`).
- **Lot Splits:** Modeled as new child `lot` records linked via append-only `SPLIT` rows in `genealogy_link`, marking the parent lot `consumed` (`quantity = 0`) to prevent double-counting.