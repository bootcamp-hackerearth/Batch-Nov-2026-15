# W5D5 - Sprint 2 API Testing & Capstone Wrap-Up (MC-25)

## Key Summary (5 Points)
1. **Automated API Integration Testing:** Flask `app.test_client()` against MySQL verifies HTTP status codes (`200`, `201`, `404`, `409`, `422`), JSON payloads, and relational persistence automatically.
2. **Fixture Isolation & Cleanup:** Test fixtures delete test-prefixed records (`TS2-*`, `ACC-*`) in foreign-key dependency order (`shipment_line` -> `shipment` -> `genealogy_link` -> `serial` -> `production_order` -> `lot`).
3. **Rule-Driven HTTP Semantics:** Missing resources return `404`, QA hold/state conflicts (`R-02`) return `409 Conflict`, and validation/duplicate/split/merge/checksum violations (`R-01`, `R-03`, `R-04`, `R-08`) return `422`.
4. **Blueprint Modularity & CORS:** Six Flask Blueprints (`lots`, `production_orders`, `serials`, `shipments`, `trace`, `recall`) under `/api/v1` with `flask-cors` prepare the backend for Sprint 3 UI integration.
5. **Sprint 2 Readiness:** All 6 MySQL tables, SQLAlchemy models, indexes/views, 21 REST endpoints, and 36 `pytest` acceptance tests are verified for External Review #2.
