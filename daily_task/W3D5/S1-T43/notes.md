# S1-T43 – Sprint 1 Architecture Review & Retrospective
## W3D5 – Foundation / Consolidation Task

## 1. Sprint 1 Overview (MFG-CP-03 Core Domain Engine)

In Sprint 1, we built the core Python domain engine for **MFG-CP-03 (Production Traceability & Lot Genealogy)**—covering lot receipt, serial check-digit validation, production consumption, split/merge operations, shipment dispatch, hold/release workflows, recursive forward/backward trace queries, recall scope calculation, and all eight business rules (`R-01` through `R-08`).

## 2. Core Modules Implemented

| Package / Module | Features & Rules Covered |
|---|---|
| `traceability/lots/lot.py` | Lot master model, status lifecycle (`available`, `hold`, `released`, `consumed`), unique `(item_id, supplier_id, lot_number)` validation (`R-03`) |
| `traceability/lots/lot_operations.py` | Lot split & merge validation (`F-04`, `R-01` exact quantity conservation, `R-02` hold block) and `SPLIT`/`MERGE` genealogy link builders |
| `traceability/serials/check_digit.py` & `serial.py` | Serial format validation and mandatory check-digit calculation/verification at registration (`F-02`, `R-08`, `T-07`) |
| `traceability/production/production_order.py` & `consumption.py` | Production order lifecycle (`F-01`) and material consumption (`F-03`, `R-02`, `T-03`) |
| `traceability/shipments/shipment.py` & `shipment_line.py` | Customer shipment dispatch for serialized and lot-tracked items (`F-05`, `R-02`) |
| `traceability/holds/hold.py` | Quality hold placement and approval-gated release (`F-08`, `R-02`) |
| `traceability/trace/genealogy_link.py` | Immutable genealogy link model and append-only `GenealogyLedger` with mandatory-reason `CORRECTION` links (`R-04`) |
| `traceability/trace/backward.py`, `forward.py`, `recall.py` | Recursive BFS backward & forward trace (`F-06`, `R-05`), recall scope & `in_stock_qty` calculation (`F-07`, `R-06`), and `TRACE_TIMEOUT_SECONDS` SLA guard (`R-07`) |

## 3. How Python Concepts Applied Across Sprint 1

1. **OOP, Inheritance & MRO (W3D1):** Modeled specialized shipment lines (`SerializedShipmentLine`, `LotShipmentLine`) inheriting from a shared base `ShipmentLine` contract.
2. **Dunder Methods (W3D2):** Used `@dataclass` equality/representation (`__repr__`, `__eq__`) and container protocols (`__len__`, `__iter__`) on `GenealogyLedger` and `Shipment`.
3. **Generators & `itertools.islice` (W3D3):** Streamed synthetic manufacturing histories lazily without exhausting RAM during large-scale trace benchmarks (`T-08`).
4. **Custom Exceptions, Context Managers & Type Hints (W3D4):** Enforced domain invariants (`ImmutableGenealogyError`, `TraceTimeoutError`) and wrapped trace execution in an SLA timing context manager (`enforce_trace_sla`).

## 4. Sprint 1 Retrospective

- **What went well:** Modular package layout kept every feature independently testable; incremental pytest suites caught model and edge-case bugs immediately.
- **What to improve for Sprint 2:** Centralize custom domain exceptions (`LotOnHoldError`, `InvalidCheckDigitError`, `DuplicateLotError`) so the upcoming Flask REST API layer can map them cleanly to HTTP `404`, `409`, and `422` responses.
- **Sprint 2 Readiness:** All in-memory domain models, business rules (`R-01`–`R-08`), and trace algorithms are verified and ready to be backed by PostgreSQL/TimescaleDB repositories and REST endpoints.