# W5D4 - Python + SQLAlchemy ORM CRUD & Session Management (MC-24)

## Key Summary (5 Points)
1. **Declarative ORM Mapping:** SQLAlchemy 2.0 `DeclarativeBase` and `Mapped[...]` / `mapped_column(...)` map Python classes directly to MySQL tables with primary/foreign keys and constraints.
2. **Engine & Session Lifecycle:** `create_engine(..., pool_pre_ping=True)` manages pooled MySQL connections via `pymysql`, while `with SessionLocal() as session:` scopes each transaction cleanly.
3. **CRUD Operations:** `session.add()` inserts rows, `session.get(Model, pk)` or `session.scalars(select(Model))` reads records, attribute assignment stages updates, and `session.delete(obj)` removes rows.
4. **Atomic Commits & Rollbacks:** `session.commit()` persists all staged changes atomically; catching `IntegrityError` and calling `session.rollback()` prevents partial writes on constraint failures.
5. **Application in MFG-CP-03:** Every Flask blueprint in `traceability/api/blueprints/` uses `SessionLocal` and `session.flush()` / `session.commit()` so split, merge, consume, and ship operations execute atomically.
