# MFG-CP-03 — Production Traceability & Lot Genealogy (Sprint 1)

- **Trainee:** Rajnish Kumar
- **Pod:** Pod 15 (`bootcamp-hackerearth/Batch-Nov-2026-15`)
- **Branch:** `RajnishK_pod15_sprint1`
- **Project:** Production Traceability & Lot Genealogy (`MFG-CP-03`)
- **Sprint 1 Window:** 16 Nov 2026 – 04 Dec 2026 (External Review #1: 07 Dec 2026)

---

## Overview

This repository houses both my **Sprint 1 Python & Tooling Daily Practice (`daily_practice/`)** and the modular core implementation of the **Production Traceability & Lot Genealogy Capstone (`traceability/`)**. Together, they cover end-to-end batch tracking across a manufacturing floor—from raw material receiving and QA holds to lot splits/merges, component consumption, customer shipments, JSON persistence, and recursive forward/backward recall tracing.

---

## Repository Structure

```text
RajnishK_pod15_sprint1/
├── daily_practice/                      # Curriculum Modules (W1D1–W3D1 | S1-T01–S1-T33)
│   ├── 1_git_github/W1D1/               # Git & GitHub workflows (S1-T01 – S1-T03)
│   ├── 2_agile_scrum/W1D2/              # Agile, Scrum & user stories (S1-T04 – S1-T06)
│   ├── 3_python_basics/W1D3/            # Setup, variables & control flow (S1-T07 – S1-T09)
│   ├── 4_loops_strings/W1D4/            # Loops & string manipulation (S1-T10 – S1-T12)
│   ├── 5_function_comprehension/W1D5/   # Functions, *args/**kwargs & comprehensions (S1-T13 – S1-T15)
│   ├── 6_Datatypes/W2D1/                # Lists, tuples, sets & split/merge logic (S1-T16 – S1-T18)
│   ├── 7_collections/W2D2/              # Dictionaries, Counters & consume/ship logic (S1-T19 – S1-T21)
│   ├── 8_oops/W2D3/                     # OOP 4 Pillars & BaseLot hierarchy (S1-T22 – S1-T24)
│   ├── 9_exception_handling/W2D4/       # Custom exceptions & error chaining (S1-T25 – S1-T27)
│   ├── 10_file_json/W2D5/               # File I/O, pathlib, CSV & JSON store (S1-T28 – S1-T30)
│   └── 11_generators_http/W3D1/         # Iterators, yield/yield from & HTTP requests (S1-T31 – S1-T33)
├── traceability/                        # MFG-CP-03 Core Application Package
│   ├── models/lot_models.py             # BaseLot (ABC), RawMaterialLot, FinishedSerialLot
│   ├── lots/                            # Lot receipt, split, and merge operations
│   ├── holds/                           # QA hold placement and release controls
│   ├── serials/                         # Finished unit serialization
│   ├── production/consume.py            # Component lot consumption into production orders
│   ├── shipments/ship.py                # Customer shipment linking
│   ├── storage/json_store.py            # JSON state persistence (lots, serials, shipments, links)
│   ├── trace/                           # Recursive generator genealogy & recall engine
│   │   ├── backward.py                  # Upstream trace (Finished -> Sub-assembly -> Raw)
│   │   ├── forward.py                   # Downstream trace (Raw -> Splits/Merges -> Finished)
│   │   └── recall.py                    # Impacted lots, shipments & customers report
│   ├── errors.py                        # Domain exceptions (404, 409 HoldConflict, 422 Validation)
│   ├── api/                             # API layer scaffolding
│   └── data/                            # Local data storage directory
├── .gitignore
└── README.md