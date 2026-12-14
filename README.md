# MFG-CP-03 - Production Traceability & Lot Genealogy

- **Trainee:** Rajnish Kumar
- **Cohort:** UST Pre-Onboarding - Pod 15 (`bootcamp-hackerearth/Batch-Nov-2026-15`)
- **Branch:** `rajnish_pod15_sprint2`
- **Milestones:** Sprint 1 Core Engine + Sprint 2 MySQL Persistence & Flask REST API

## Overview
A modular Python, SQLAlchemy, MySQL, and Flask backend system for tracking manufacturing batch genealogy from raw material receipt to customer delivery. Enforces QA holds (`F-08`, `R-02`), quantity-conserving splits (`R-01`), compatible merges (`R-04`), duplicate lot prevention (`R-03`), production order consumption (`F-03`), modulo-10 serial check digits (`R-08`), recursive forward/backward tracing (`F-06`, `R-05`), and isolated recall reporting (`F-07`, `R-06`).

## Sprint 2 Architecture
- `traceability/sql/` - MySQL DDL scripts (`01` through `04`) for 6 tables, foreign keys, check constraints, indexes, and inventory view.
- `traceability/db/` - SQLAlchemy 2.0 engine (`SessionLocal`) and 6 ORM models (`Lot`, `ProductionOrder`, `Serial`, `GenealogyLink`, `Shipment`, `ShipmentLine`).
- `traceability/api/` - Flask app factory, CORS config, and 6 `/api/v1` blueprints (`lots`, `production_orders`, `serials`, `shipments`, `trace`, `recall`).
- `traceability/postman/` - Importable Postman collection (`MFG_CP03_Sprint2_Collection.json`).
- `traceability/tests/` - Pytest unit and MySQL integration acceptance suite (`36` tests covering `T-01` to `T-08`).
- `daily_practice/` - Sprint 2 curriculum notes and SQL/ORM scripts (`W4D1` through `W5D5`).

## Setup & Verification
1. Activate virtual environment: `.\venv\Scripts\Activate.ps1`
2. Run acceptance test suite: `pytest -v`
3. Start Flask API server: `python -m traceability.api.run`
