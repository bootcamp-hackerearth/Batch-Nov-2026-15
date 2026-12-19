# S2-T28 – Flask-Migrate & Sprint 2 Project Completion

## 1. What is Flask-Migrate?

Flask-Migrate is an extension used in Flask projects to manage changes in the database structure. It works with SQLAlchemy and Alembic.

For example, if we add a new column to an existing model, Flask-Migrate helps update the database table without creating the table again.

## 2. Why do we use Flask-Migrate?

- To manage changes in database tables.
- To add or remove columns.
- To keep track of database changes.
- To apply changes without manually modifying the database every time.

## 3. Important terms

- **Migration:** A file that contains database structure changes.
- **Alembic:** The tool used by Flask-Migrate to manage migrations.
- **Upgrade:** Applies changes to the database.
- **Downgrade:** Reverses the applied changes.
- **Revision:** A version of a migration.

## 4. Important commands

```bash
flask db init
```
Creates the migrations folder.

```bash
flask db migrate -m "Add new column"
```
Creates a migration file based on model changes.

```bash
flask db upgrade
```
Applies the migration to the database.

```bash
flask db downgrade
```
Reverses the latest migration.

## 5. Application in MFG-CP-03

Our MFG-CP-03 project uses SQLAlchemy models such as Lot, ProductionOrder, Serial, GenealogyLink and Shipment.

If we need to add a new column to any of these models, Flask-Migrate can help update the corresponding MySQL table.

For example, if we add an expiry date to the Lot model, we can create and apply a migration to update the database.

## 6. Sprint 2 Project Completion

Before completing Sprint 2, we should check that:

- All required features are implemented.
- Database models and relationships are correct.
- APIs are working properly.
- Automated tests are passing.
- Error handling and validations are working.
- The project is ready for demonstration.

## 7. What I learned

Flask-Migrate helps manage database structure changes. It uses Alembic to create and manage migration files. The upgrade command applies changes, while downgrade reverses them. It makes database updates easier to manage in an existing project.