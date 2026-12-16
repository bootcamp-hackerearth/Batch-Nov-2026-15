# Flask-Migrate

## Core Concepts

### 1. What is Flask-Migrate?
- Flask-Migrate is an extension used to manage database schema changes in Flask applications.
- It uses Alembic internally.
- It helps update database tables without deleting existing data.

### 2. Installation

```bash
pip install Flask-Migrate
```

### 3. Configuration

Initialize Flask-Migrate in the application:

```python
from flask_migrate import Migrate
from extensions import db

migrate = Migrate()
migrate.init_app(app, db)
```

### 4. Important Migration Commands

| Command | Purpose |
|---|---|
| `flask db init` | Initialize migration repository |
| `flask db migrate -m "message"` | Generate migration script |
| `flask db upgrade` | Apply migrations to database |
| `flask db downgrade` | Revert the latest migration |
| `flask db history` | View migration history |
| `flask db current` | Show current migration version |

### 5. Migration Workflow

1. Modify SQLAlchemy models.
2. Generate a migration using `flask db migrate`.
3. Review the generated migration script.
4. Apply changes using `flask db upgrade`.
5. Verify the database schema.

### 6. Important Concepts

- **Migration:** A version-controlled database schema change.
- **Revision:** A migration script representing a schema change.
- **Upgrade:** Applies database changes.
- **Downgrade:** Reverts database changes.
- **Alembic:** Database migration tool used internally by Flask-Migrate.
- **Autogenerate:** Detects differences between SQLAlchemy models and the database schema.