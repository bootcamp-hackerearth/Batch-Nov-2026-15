# S2-T28: Flask-Migrate & Sprint 2 Completion — Study Notes

* **Project:** MFG-CP-03 (Production Traceability & Lot Genealogy)
* **Day / Ref:** W5D5 (MC-25, Day 25) — `day25-migrations-sprint2` / `feature/sprint2-complete`
* **Date:** 18-12-2026

---

## 1. Core Concept in 5 Simple Points

1. **What Flask-Migrate Does:** Wraps Alembic for Flask-SQLAlchemy so schema changes (new tables, columns, indexes) are tracked as versioned Python migration scripts instead of manual `ALTER TABLE` commands.
2. **Core Workflow:** `flask db init` creates the `migrations/` folder once; `flask db migrate -m "..."` diffs your SQLAlchemy models against the database and generates a migration script; `flask db upgrade` applies it.
3. **Why Not `db.create_all()` in Production:** `db.create_all()` only creates missing tables—it cannot add columns, modify constraints, or roll back (`flask db downgrade`) without dropping data.
4. **Secrets & `.env.example`:** Database credentials and `SECRET_KEY` live in `.env` (gitignored), while `.env.example` is committed with placeholder values so teammates know which environment variables are required.
5. **Sprint 2 Readiness:** Combining versioned migrations, all 10 TDD Section 14 endpoints, automated `pytest` tests, an exported Postman collection, and a clear API `README.md` makes the backend reproducible and demo-ready.

---

## 2. Key Commands

| Command | Purpose |
| :--- | :--- |
| `flask db init` | Initializes the `migrations/` directory (run once per project). |
| `flask db migrate -m "msg"` | Auto-generates a new revision script from model changes. |
| `flask db upgrade` | Applies pending migrations to the target database. |
| `flask db downgrade` | Reverts the most recent migration. |
| `flask db stamp head` | Marks an existing database as up-to-date with the latest migration without re-creating existing tables. |

---

## 3. Practical Application in MFG-CP-03

In **MFG-CP-03**, `migrations/` tracks all 7 tables (`lot`, `production_order`, `serial`, `genealogy_link`, `shipment`, `shipment_line`, `hold`) so future Sprint 3 schema updates (such as adding new traceability metadata columns) can be rolled out cleanly across environments.