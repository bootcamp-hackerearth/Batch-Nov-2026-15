# Production Traceability & Lot Genealogy

- **Capstone Project:** MFG-CP-03
- **POD:** 15 – Batch November 2026
- **Domain:** Manufacturing
- **Sub-Domain:** Shop Floor Execution

## Overview
A Python-based shop-floor traceability and lot genealogy system that tracks raw material lots through QA holds, splits, merges, production consumption, finished serialization, and customer shipments with full forward/backward recall.

## Key Modules & Capabilities
- **Lot Management:** Receive raw materials, place/release QA holds, split, and merge lots.
- **Production & Serials:** Consume lots into production orders and generate finished serial numbers.
- **Traceability & Audit:** Backward/forward genealogy tracing, recall lookup, and text report export.
- **Persistence & Tests:** JSON state save/load and automated `pytest` unit test suite.

## Quick Start
```powershell
# 1. Activate virtual environment
.\.venv\Scripts\Activate.ps1

# 2. Launch interactive CLI menu
python -m traceability.menu

# 3. Run unit tests
pytest -v
```

## POD 15 Contributors
- Vethavarshini Rajakumar (`@vethavarshini`)
- Rajnish Kumar (`@Rajnishtheone`)