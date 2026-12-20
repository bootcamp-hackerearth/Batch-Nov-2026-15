# Flask-Migrate & Sprint 2 Project Completion

## 1. Flask-Migrate

- Flask-Migrate is an extension used to manage database schema changes in Flask applications.
- It uses **Alembic** internally.
- A migration is a version-controlled record of database structure changes.
- It helps keep database tables and SQLAlchemy models in sync.

### Important Commands

| Command | Purpose |
|---|---|
| `flask db init` | Initialize migrations folder (one time only) |
| `flask db migrate -m "message"` | Generate a migration file |
| `flask db upgrade` | Apply migrations to database |
| `flask db downgrade` | Revert the previous migration |
| `flask db history` | View migration history |
| `flask db current` | Check current database revision |

### Migration Workflow

1. Create or modify SQLAlchemy models.
2. Run `flask db migrate` to generate a migration.
3. Review the generated migration file.
4. Run `flask db upgrade` to apply changes.
5. Verify the database tables and columns.

### Important Points

- `migrations/` stores migration scripts and configuration.
- `alembic_version` tracks the current database revision.
- Migration files should be committed to Git.
- Never commit `.env` or database passwords.
- `migrate` generates changes; `upgrade` applies them.
- Do not run `db init` again if the migrations folder already exists.

---

## 2. Sprint 2 Project Completion

**Project:** Production Tracer – Lot Genealogy and Traceability

**Technology Stack:**
- Python
- Flask REST API
- SQLAlchemy
- MySQL
- Pytest
- Git and GitHub

### Important Business Concepts

**1. Lot:** A quantity of raw material or finished product identified by a unique lot number.

**2. Split:** Dividing one parent lot into multiple child lots. Total child quantity must equal parent quantity.

**3. Merge:** Combining multiple lots while maintaining genealogy records.

**4. Consumption:** Recording the usage of component lots during production.

**5. Serial Number:** A unique identifier assigned to a finished product.

**6. Genealogy:** Records the relationship between parent lots, child lots and finished products.

**7. Backward Traceability:** Finding the raw materials and source lots used to manufacture a product.

**8. Forward Traceability:** Finding all finished products and shipments affected by a particular source lot.

**9. Recall:** Identifying affected products and shipments when a component or lot has a quality issue.

**10. Hold and Release:** A held lot cannot be used in production until it is officially released.

---

## 3. Project Completion Checklist

Before completing Sprint 2:

1. Verify that all assigned user stories are implemented.
2. Check each user story's acceptance criteria.
3. Run unit and integration tests using Pytest.
4. Verify API endpoints and response status codes.
5. Check database tables, relationships and constraints.
6. Verify migration status.
7. Check that `.env` is excluded from Git.
8. Maintain `.env.example` with placeholder values.
9. Update README with installation and execution instructions.
10. Keep the Postman collection in the project repository.
11. Document important design decisions and limitations.
12. Commit and push completed work to GitHub.

### Important Git Commands

```powershell
git status
git diff
git add .
git commit -m "Complete Sprint 2 tasks"
git push
```

---

## 4. Important Things to Remember

- A successful migration generation does not mean the database has been updated. Run `upgrade`.
- Always review generated migration files before applying them.
- A feature is complete only when its acceptance criteria and tests pass.
- Never commit environment files or passwords.
- Keep migration scripts in the existing project repository.
- Verify the final Git push before considering the work submitted.

**Final Goal:** Complete all Sprint 2 user stories, verify functionality through tests, maintain proper database migrations and submit clean, documented code to GitHub.