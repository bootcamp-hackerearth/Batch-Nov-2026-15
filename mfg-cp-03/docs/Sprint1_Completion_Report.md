# Sprint 1 Completion Report - MFG-CP-03

## 1. Project-specific tasks identified (Category B)
Sprint 1 has 45 tasks: 30 learning/guided hands-on tasks (general, already done) and 15 "MFG-CP-03 Project Task" rows.

| Task | Work | Status |
|---|---|---|
| S1-T03 | Repo folder structure from TDD section 20 + README with problem statement | Done (git repo creation/commit is a manual step) |
| S1-T06 | User stories + acceptance criteria for F-01..F-08 | Done in `docs/user_stories.md` (GitHub board is manual) |
| S1-T09 | `config.py` with the 4 settings, defaults from TDD 19, secrets in `.env` | Done |
| S1-T12 | Classes `Lot`, `ProductionOrder` | Done (`models.py`) |
| S1-T15 | Classes `Serial`, `GenealogyLink` | Done |
| S1-T18 | Classes `Shipment`, `ShipmentLine` | Done |
| S1-T21 | Backward trace as pure function | Done |
| S1-T24 | Forward trace + recall, serial check digit as pure functions | Done |
| S1-T27 | F-01 Lot master, F-02 Serial numbers | Done |
| S1-T30 | F-03 Consumption, F-04 Splits and merges | Done |
| S1-T33 | F-05 Shipment | Done |
| S1-T36 | F-06 Trace queries, F-07 Recall scope | Done |
| S1-T39 | F-08 Hold and release; R-01, R-02, R-03 | Done |
| S1-T42 | R-04, R-05, R-06, R-07, R-08 | Done |
| S1-T45 | pytest for every function; all green | Done (see section 4) |

## 2. Features implemented
F-01 to F-08 and rules R-01 to R-08 as described in `README.md`. Extras needed as dependencies: production-order and finished-goods-lot creation, a synthetic data generator (seed 42, 10 components, 3 products, 12 months, ~1.0M links, 5 scripted scenarios) and `python -m traceability.demo`.

## 3. Important files
`traceability/{config,errors,models,validation,store,genealogy,demo}.py`; `lots/`, `production/`, `serials/`, `shipments/`, `trace/`, `holds/`; `data/synthetic/generator.py`; 14 test modules in `tests/`; `docs/`.

## 4. Testing performed (what was actually run)
- **142 test cases passed, 0 failed**, including T-01..T-08 and the full 1,000,927-link performance test.
- **Important caveat:** `pytest` could not be installed in the build environment (no network). The tests are written for pytest (fixtures, `parametrize`, `raises`, markers) but were executed with a small throwaway runner that implements only those features. They have **not** been run under real pytest; please run `pytest` once locally. If a difference appears it will most likely be in the test harness, not the domain code.
- Mutation check: disabling the hold guard failed 6 tests; removing split-child traversal failed 5; both were reverted.
- T-08 measured: 1,000,927 links generated in ~10 s (~515 MB RAM); forward + backward + recall in ~0.1 s (limit 300 s).
- `python -m traceability.demo` runs end to end.
- Not tested: Python versions other than 3.12, Windows, concurrent access (the store is not thread-safe).

## 5. Incomplete requirements and limitations
- In-memory storage only; no REST API, MySQL, migrations, UI or login (Sprints 2-4, per backlog).
- Storing ~1M links takes ~0.5 GB RAM in this representation.
- No legacy-data cut-off policy; such orders are only flagged in backward traces.
- Per-order (not per-unit) consumption granularity means recall scope is as precise as the recorded data allows.
- Git history, branches, tags, GitHub board and screenshots/evidence are manual team tasks.
- Conflicts and assumptions: `docs/decisions_and_assumptions.md` (notably Python vs the TDD's Java stack, and the `in_stock_qty` definition).

## 6. Running the project
`pip install -r requirements.txt`, then `pytest`, `pytest -m "not slow"`, or `python -m traceability.demo` (see README).
