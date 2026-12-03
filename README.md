# MFG-CP-03 — Production Traceability & Lot Genealogy

- **Trainee:** Rajnish Kumar
- **Cohort:** UST Pre-Onboarding — Pod 15 (`bootcamp-hackerearth/Batch-Nov-2026-15`)
- **Branch:** `RajnishK_pod15_sprint1`
- **Milestone:** Sprint 1 Capstone & Daily Practice (External Review #1: 07 Dec 2026)

## Overview

A modular Python backend system for tracking manufacturing batch genealogy from raw material receipt to customer delivery. The application enforces quality-assurance (QA) holds, lot splits and merges, component consumption, JSON state persistence, and recursive forward/backward recall tracing.

## Project Structure

```text
RajnishK_pod15_sprint1/
├── traceability/                    # Core MFG-CP-03 Application Package
│   ├── models/lot_models.py         # OOP hierarchy: BaseLot (ABC), RawMaterialLot, FinishedSerialLot
│   ├── lots/                        # Lot receipt, split, and merge operations
│   ├── holds/                       # QA hold placement and release controls
│   ├── serials/                     # Finished unit serialization
│   ├── production/consume.py        # Component lot consumption into production orders
│   ├── shipments/ship.py            # Customer shipment linking
│   ├── storage/json_store.py        # JSON persistence layer (lots, serials, shipments, links)
│   ├── trace/                       # Recursive generator genealogy & recall engine
│   │   ├── backward.py              # Upstream trace (Finished -> Sub-assembly -> Raw)
│   │   ├── forward.py               # Downstream trace (Raw -> Splits/Merges -> Finished)
│   │   └── recall.py                # Impacted lots, shipments & customers report
│   ├── errors.py                    # Custom domain exceptions (404, 409, 422)
│   └── api/                         # API layer scaffolding
├── daily_practice/                  # Sprint 1 Curriculum Labs & Notes (W1D1–W3D1 | S1-T01–S1-T33)
│   ├── 1_git_github/                # Git branching & Conventional Commits
│   ├── 2_agile_scrum/               # User stories, acceptance criteria & Scrum ceremonies
│   ├── 3_python_basics/             # Environment setup, variables & control flow
│   ├── 4_loops_strings/             # Loops & batch/serial string formatting
│   ├── 5_function_comprehension/    # Modular functions & comprehensions
│   ├── 6_Datatypes/                 # Lists, tuples, sets & split/merge validation
│   ├── 7_collections/               # Dictionaries & Counters for consumption/shipments
│   ├── 8_oops/                      # OOP 4 Pillars & BaseLot domain models
│   ├── 9_exception_handling/        # Custom exceptions & error chaining
│   ├── 10_file_json/                # File I/O, pathlib, CSV & JSON persistence
│   └── 11_generators_http/          # Iterators, yield/yield from & HTTP requests
├── .gitignore
└── README.md
```

## Core Features & Business Rules

### Functional Scope (`F-01` – `F-08`)
- **Lot & Serial Modeling (`F-01`, `F-02`):** Abstract `BaseLot` blueprint extended by `RawMaterialLot` and `FinishedSerialLot` with encapsulated quantity checks.
- **Consumption & Shipments (`F-03`, `F-05`):** Dictionary-indexed (`O(1)`) lookups to consume component lots into production orders (`po_id`) and link finished lots to customer shipments (`ship_id`).
- **QA Hold Governance (`F-04`):** Blocks suspect batches from processing or shipping until released with a valid `qa_ref`.
- **Genealogy & Recall Engine (`F-06`, `F-07`):** Recursive `yield` / `yield from` generators with `visited` cycle protection to trace upstream root causes (`backward.py`), downstream splits/merges (`forward.py`), and impacted customer recall reports (`recall.py`).
- **Persistence & Error Handling (`F-08`):** Saves and reloads state to JSON via `pathlib.Path` (`json_store.py`) and enforces rules through custom exceptions (`NotFoundError` 404, `HoldConflictError` 409, `ValidationError` 422).

### Enforced Rules (`R-01` – `R-06`)
- **R-01:** Split child quantities must equal the exact parent lot quantity.
- **R-02:** Lots on `hold` raise `HoldConflictError (409)` on split, merge, consume, or ship attempts.
- **R-03:** Duplicate `(item_id, supplier_id, batch_no)` receiving entries are rejected (`422`).
- **R-04:** Merged lots must share the same `item_id` and `supplier_id` (`422`).
- **R-05:** Quantities cannot drop below zero (`422`).
- **R-06:** Only unheld lots with sufficient stock can be shipped (`422`).

## Getting Started

### Prerequisites
- Python 3.10+
- `requests` (`pip install requests`)

### Run Capstone Modules
```bash
# OOP Lot Hierarchy
python traceability/models/lot_models.py

# Custom Domain Exceptions
python traceability/errors.py

# Component Consumption & Customer Shipments
python traceability/production/consume.py
python traceability/shipments/ship.py

# JSON Persistence
python traceability/storage/json_store.py

# Recursive Traceability & Customer Recall Report
python traceability/trace/backward.py
python traceability/trace/forward.py
python traceability/trace/recall.py
```

## Daily Practice (`daily_practice/`)

Covers Sprint 1 backlog tasks `S1-T01` through `S1-T33` across 11 topic modules (`1_git_github` to `11_generators_http`), each organized with concept notes (`notes.md`), standalone practice scripts, and capstone prep implementations.