# Flask-Migrate

## Topics Covered
- Flask-Migrate setup and database migrations.
- Initial database migration using Alembic.
- Environment-based configuration using `.env`.

## Work Completed

1. Installed and configured Flask-Migrate.
2. Updated `extensions.py` to initialize Flask-Migrate.
3. Updated `app.py` to connect the migration extension.
4. Updated `config.py` for environment-based database configuration.
5. Initialized the migration repository using:
   ```powershell
   flask db init
   ```
6. Generated the initial migration:
   ```powershell
   flask db migrate -m "Initial database migration"
   ```
7. Checked existing database indexes and verified there were no NULL values in `supplier_id`.
8. Removed duplicate index creation from the initial migration.
9. Applied the migration successfully:
   ```powershell
   flask db upgrade
   ```
10. Verified the current migration revision:
    ```powershell
    flask db current
    ```

**Current database revision:** `a19193eb9fef (head)`
![alt text](image.png)