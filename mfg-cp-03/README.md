# MFG-CP-03 - Production traceability & lot genealogy (Sprint 1)

Manufacturing / Shop Floor Execution (MES). Sprint 1 delivers the **core Python modules and pytest
suite** for lot and serial genealogy. The REST API + database (Sprint 2), front-end pages (Sprint 3)
and Flask client (Sprint 4) are intentionally not part of this deliverable.

## Problem statement

When a quality issue is found, teams spend days tracing which lots and serial numbers went into which
products and where they were shipped. Recall scope is often wider than necessary because records are
incomplete. Slow and imprecise traceability increases recall cost and regulatory risk.

**Objectives:** trace any finished good back to its component lots and forward to its customers within
minutes; limit recall scope to affected lots by design. **Success measures:** trace query < 5 minutes;
lot consumption recorded for 100% of tracked components.

## What is implemented

| Feature | Module | Rules enforced |
|---|---|---|
| F-01 Lot master | `lots/lot.py` | R-03 unique lot number per item + supplier |
| F-02 Serial numbers | `serials/serial.py` | `PRODUCT-YYYYMMDD-NNNNNN-C`, check digit, unique, R-08 |
| F-03 Consumption | `production/consume.py` | quantity never below zero, R-02 |
| F-04 Splits and merges | `lots/split.py`, `lots/merge.py` | R-01, link rows for every split/merge |
| F-05 Shipment | `shipments/ship.py` | serials/lots linked to order and lots, R-02 |
| F-06 Trace queries | `trace/backward.py`, `trace/forward.py` | R-05 no pruning, R-07 time guard |
| F-07 Recall scope | `trace/recall.py` | R-06 only affected serials/shipments/customers |
| F-08 Hold and release | `holds/hold.py` | R-02, release needs approval ref |
| Settings | `config.py` | DATABASE_URL, SERIAL_PREFIX_LENGTH, RECALL_MAX_DEPTH, TRACE_TIMEOUT_SECONDS |
| Append-only genealogy | `genealogy.py` | R-04 (corrections are new rows with a reason) |

Errors map to the HTTP codes in TDD section 14 (`errors.py`): `ValidationError` 422,
`ConflictError` 409, `NotFoundError` 404, so Sprint 2 only has to translate them.

## Prerequisites

Python 3.10 or newer (developed on 3.12). No runtime dependencies. `pytest` for the tests.

## Setup and run

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
python -m pip install python-dotenv
pip install -r requirements.txt
cp .env.example .env                 # optional - defaults already match TDD section 19
```

There is no database, backend server or front-end in Sprint 1: data lives in an in-memory store
(`store.py`) that Sprint 2 replaces with SQLAlchemy models. Nothing needs to be started.

## How to test the main functionality

```bash
pytest                       # all tests, including T-08 on ~1 million links (~15 s)
pytest -m "not slow"         # everything except T-08
python -m traceability.menu_demo  # scripted walk-through of F-01..F-08 with printed trace + recall output
```

Acceptance tests from the BRD map to tests as follows (full matrix in `docs/traceability_matrix.md`):

| BRD test | Test function |
|---|---|
| T-01 / T-02 | `test_split_merge.py::test_t01_split_sums_accepted`, `::test_t02_invalid_split_is_422_and_changes_nothing` |
| T-03 | `test_consume.py::test_t03_consumption_on_hold_is_409` |
| T-04 | `test_backward_trace.py::test_t04_serial_made_from_lots_a_and_b` |
| T-05 | `test_forward_trace.py::test_t05_forward_trace_lot_a` |
| T-06 | `test_recall.py::test_t06_recall_of_lot_a_excludes_s9_and_c3` |
| T-07 | `test_serials.py::test_t07_wrong_check_digit_is_422` |
| T-08 | `test_synthetic_and_performance.py::test_t08_trace_of_12_months_and_1m_links_under_5_minutes` |

Minimal usage:

```python
from traceability.store import TraceabilityStore
from traceability.lots.lot import create_lot
from traceability.trace.recall import recall_scope

store = TraceabilityStore()
lot = create_lot(store, item_id="STEEL", lot_number="L-1", quantity=100, unit="kg", supplier_id="S1")
print(recall_scope(store, "L-1")["in_stock_qty"])      # Decimal('100.000')
```

Default test credentials: not applicable (no authentication in Sprint 1; session login is Sprint 4).

## Project layout (TDD section 20)

```
traceability/
  config.py  errors.py  models.py  validation.py  store.py  genealogy.py  demo.py
  lots/        lot.py split.py merge.py        (F-01, F-04)
  production/  consume.py orders.py            (F-03)
  serials/     serial.py                       (F-02)
  shipments/   ship.py                         (F-05)
  trace/       backward.py forward.py recall.py _guard.py   (F-06, F-07)
  holds/       hold.py                         (F-08)
  api/                                         (Sprint 2 - empty)
  data/synthetic/generator.py                  (seed 42; 10 components, 3 products, 12 months, ~1M links)
  tests/                                       (T-01..T-08 and unit tests)
docs/  user_stories.md  traceability_matrix.md  decisions_and_assumptions.md  Sprint1_Completion_Report.md
```

## Design decisions (TDD section 21)

- **Genealogy storage:** relational-style append-only link rows plus in-memory adjacency indexes, walked
  breadth-first. A graph store is unnecessary: every trace is a bounded walk over dictionaries, and the same
  rows map directly onto the `genealogy_link` table and a recursive query in Sprint 2.
- **Serial format:** `PRODUCT-YYYYMMDD-NNNNNN-C`, product code = `SERIAL_PREFIX_LENGTH` (4) characters A-Z/0-9.
  C = (sum of every digit in product code + date + sequence) mod 10; letters are ignored.
  Example: `FG01-20260115-000001-9` (1 + 17 + 1 = 19).
- **Split modelling:** child lots, not quantity records. The parent ends at quantity 0 / status `consumed`,
  and each child has a `split` link carrying its quantity. Merge is the mirror image with `merge` links.
- **Pure trace functions:** `backward_trace`, `forward_trace` and `build_recall_report` only read their inputs;
  `trace_backward`, `trace_forward`, `recall_scope` are thin store-facing wrappers.
- **Unknown reference vs bad value:** a missing order/lot/serial is 404; a bad value or rule breach is 422;
  a state conflict (hold) is 409. Checks run in that order: 404, input shape, state 409, business 422.

Conflicts between the documents and every assumption made are in `docs/decisions_and_assumptions.md`.

## Known limitations

See `docs/Sprint1_Completion_Report.md`. In short: in-memory storage only, no API/UI/auth (later sprints),
legacy records without lot data are flagged in traces but no cut-off policy is implemented.
