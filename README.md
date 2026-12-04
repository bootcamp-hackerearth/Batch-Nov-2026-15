# MFG-CP-03 — Production Traceability & Lot Genealogy

- **Trainee:** Rajnish Kumar
- **Cohort:** UST Pre-Onboarding — Pod 15 (`bootcamp-hackerearth/Batch-Nov-2026-15`)
- **Branch:** `RajnishK_pod15_sprint1`
- **Milestone:** Sprint 1 Capstone & Daily Practice

## Overview

A modular Python backend system for tracking manufacturing batch genealogy from raw material receipt to customer delivery. The application enforces quality-assurance (QA) holds, lot splits and merges, production order consumption, check-digit serialization, JSON state persistence, and recursive forward/backward recall tracing.

## Project Structure

```text
RajnishK_pod15_sprint1/
├── traceability/                    # Core MFG-CP-03 Application Package
│   ├── config.py                    # Typed environment configuration loader
│   ├── .env.example                 # Environment variable template
│   ├── errors.py                    # Custom domain exceptions (404, 409, 422)
│   ├── utils.py                     # Closures, @functools.wraps decorators & itertools helpers
│   ├── models/lot_models.py         # OOP hierarchy: BaseLot (ABC), RawMaterialLot, FinishedSerialLot
│   ├── lots/                        # Lot receipt (lot.py), split (split.py), and merge (merge.py)
│   ├── holds/hold.py                # QA hold placement and release controls
│   ├── serials/serial.py            # Finished unit serialization & modulo-10 check digit
│   ├── production/                  # ProductionOrder lifecycle (orders.py) & consumption (consume.py)
│   ├── shipments/ship.py            # Customer shipment linking
│   ├── storage/json_store.py        # JSON persistence layer (lots, serials, shipments, links)
│   ├── trace/                       # Recursive generator genealogy & recall engine
│   │   ├── backward.py              # Upstream trace (Finished -> Sub-assembly -> Raw)
│   │   ├── forward.py               # Downstream trace (Raw -> Splits/Merges -> Finished)
│   │   └── recall.py                # Impacted lots, serials, stock, shipments & customers report
│   └── tests/                       # Pytest acceptance test suite (T-01 through T-08)
│       ├── conftest.py              # Shared factory state fixtures
│       └── test_t01.py .. test_t08.py
├── daily_practice/                  # Sprint 1 Curriculum Labs & Notes (W1D1–W3D1 | S1-T01–S1-T33)
├── .gitignore
└── README.md
```

## Core Features, Business Rules & Acceptance Tests

### Functional Scope (`F-01` – `F-08`)
- **Lot Master & Serialization (`F-01`, `F-02`):** Abstract `BaseLot` hierarchy (`RawMaterialLot`, `FinishedSerialLot`) with encapsulated quantity validation and `PRODUCT-YYYYMMDD-NNNNNN-C` serial formatting.
- **Consumption & Production Orders (`F-03`):** `ProductionOrder` lifecycle tracking (`planned` -> `in_progress` -> `completed`) and dictionary-indexed (`O(1)`) component lot consumption (`po_id`).
- **Lot Splits & Merges (`F-04`):** Quantity-conserving splits (`-S1`, `-S2`) and same-item/supplier merges with append-only genealogy links.
- **Customer Shipments (`F-05`):** Links finished lots and serials to customer shipments (`ship_id`) while deducting available stock.
- **Recursive Genealogy & Recall Scope (`F-06`, `F-07`):** Lazy `yield` / `yield from` generators with `visited` cycle protection for upstream root-cause tracing (`backward.py`), full downstream tracing (`forward.py`), and recall scope reporting (`recall.py`).
- **QA Hold Governance (`F-08`):** Blocks suspect lots from splitting, merging, consuming, or shipping until released with a valid `qa_approval_ref`.

### Enforced Rules (`R-01` – `R-08`)
- **R-01:** Split child quantities must be strictly positive and sum to the exact parent lot quantity (`422`).
- **R-02:** Lots on `hold` are blocked from split, merge, consume, and ship operations (`409`).
- **R-03:** Duplicate `(item_id, supplier_id, lot_number)` receiving entries are rejected (`422`).
- **R-04:** Merged lots must share the same `item_id` and `supplier_id` (`422`).
- **R-05:** Forward trace traverses all downstream splits, merges, and shipments without pruning.
- **R-06:** Recall reports isolate only shipments and customers tied to impacted lots.
- **R-07:** Genealogy edges (`split`, `merge`, `consume`) are recorded as append-only audit records.
- **R-08:** Serial numbers must match `PRODUCT-YYYYMMDD-NNNNNN-C` with a valid modulo-10 digit checksum.

### Acceptance Test Mapping (`T-01` – `T-08`)
| Test ID | Test File | Verified Scenario |
| :--- | :--- | :--- |
| **T-01** | `traceability/tests/test_t01.py` | Lot creation, `R-03` duplicate rejection, and valid 60/40 split (`R-01`) |
| **T-02** | `traceability/tests/test_t02.py` | Parametrized rejection of invalid/unbalanced split quantities (`R-01`) |
| **T-03** | `traceability/tests/test_t03.py` | QA hold/release workflow and `R-02` blocks across split, merge, consume, and ship |
| **T-04** | `traceability/tests/test_t04.py` | Valid same-item/supplier merge and `R-04` mismatch rejection |
| **T-05** | `traceability/tests/test_t05.py` | Production order completion, component consumption, and decorated backward trace (`F-03`, `F-06`) |
| **T-06** | `traceability/tests/test_t06.py` | Unpruned forward trace (`R-05`) and isolated recall report (`F-07`, `R-06`) |
| **T-07** | `traceability/tests/test_t07.py` | Parametrized `PRODUCT-YYYYMMDD-NNNNNN-C` format and modulo-10 check digit validation (`R-08`) |
| **T-08** | `traceability/tests/test_t08.py` | JSON round-trip persistence (`pathlib`), OOP dunders (`__eq__`, `__len__`), closures, and `itertools` helpers |

## Setup & Execution

```powershell
# 1. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install pytest python-dotenv

# 2. Run full acceptance test suite (22 tests)
pytest -v

# 3. Run individual capstone modules from repository root
python -m traceability.config
python -m traceability.models.lot_models
python -m traceability.production.orders
python -m traceability.utils
python -m traceability.trace.backward
python -m traceability.trace.forward
python -m traceability.trace.recall
python -m traceability.storage.json_store
```