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
traceability/
    data/
        synthetic_generator.py
    holds/
        hold.py
    lots/
        lot.py
        lot_operations.py
    production/
        consumption.py
        production_order.py
    serials/
        check_digit.py
        serial.py
    shipments/
        shipment.py
        shipment_line.py
    trace/
        backward.py
        forward.py
        genealogy_link.py
        recall.py
api/
tests/
data/
    synthetic/