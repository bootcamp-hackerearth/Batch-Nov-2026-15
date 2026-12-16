# S2-T25: SQLAlchemy ORM Models & CRUD in Flask — Study Notes

* **Project:** MFG-CP-03 (Production Traceability & Lot Genealogy)
* **Day / Ref:** W5D4 (MC-24, Day 24) — `day24-sqlalchemy` / `feature/orm-models`
* **Date:** 17-12-2026

---

## 1. Core Concept in 5 Simple Points

1. **What an ORM Does:** SQLAlchemy maps Python classes (`db.Model`) to database tables and class attributes (`db.Column`) to table columns, so you can work with Python objects instead of writing raw SQL strings for every CRUD operation.
2. **Session Lifecycle:** `db.session` tracks changes in memory (`add`, `delete`, attribute edits) and sends them to MySQL inside a transaction when you call `db.session.commit()` (or undoes them with `db.session.rollback()`).
3. **One-to-Many Relationships:** `db.ForeignKey` creates the database link on the "many" side, while `db.relationship(..., back_populates=...)` lets you navigate between parent and child objects directly in Python (e.g., `shipment.lines` or `author.books`).
4. **Replacing In-Memory Data:** Moving from Python lists/dicts to ORM models gives Flask APIs real persistence, database-level constraints (`UNIQUE`, `CHECK`, `NOT NULL`), and safe concurrency across requests.
5. **Serialization (`to_dict()`):** ORM instances aren't directly JSON-serializable, so adding a `to_dict()` helper on each model converts rows cleanly for `jsonify()`.

---

## 2. Key Terms & SQLAlchemy Building Blocks

| Building Block | Purpose |
| :--- | :--- |
| `db = SQLAlchemy()` | Extension instance initialized with `db.init_app(app)` in the App Factory. |
| `db.Model` / `db.Column` | Base class and column definitions mapping Python fields to MySQL types. |
| `db.ForeignKey("table.col")` | Enforces referential integrity between child and parent tables. |
| `db.relationship()` | Python-level navigation between related models (one-to-many / many-to-one). |
| `db.session.get(Model, id)` | Fast primary-key lookup (returns `None` if not found). |
| `db.session.commit()` / `rollback()` | Persists or reverts pending ORM changes cleanly. |

---

## 3. Practical Application in MFG-CP-03

In **MFG-CP-03**, `db/models.py` already maps all 7 tables (`lot`, `production_order`, `serial`, `genealogy_link`, `shipment`, `shipment_line`, `hold`) and uses a one-to-many relationship between `ShipmentModel` and `ShipmentLineModel`:

```python
class ShipmentModel(db.Model):
    __tablename__ = "shipment"
    ship_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    customer_id = db.Column(db.Integer, nullable=False)
    lines = db.relationship("ShipmentLineModel", backref="shipment", cascade="all, delete-orphan")
```

---

## 4. Key Doubts & Clarifications

* **Why do I need `db.session.rollback()` when an `IntegrityError` happens?**
  * A failed commit leaves the SQLAlchemy session in an invalid state; calling `db.session.rollback()` clears it so subsequent requests don't fail.
* **What is the difference between `db.create_all()` and `schema.sql`?**
  * `db.create_all()` creates any missing tables from ORM models (great for labs and in-memory SQLite tests), while `schema.sql` or migrations (Flask-Migrate/Alembic) manage production schema changes safely.