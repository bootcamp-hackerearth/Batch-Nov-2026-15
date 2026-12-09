# W4D2 – Blueprints & the App Factory (MC-17)

## Key Summary (5 Points)
1. **Application Factory (`create_app()`):** Wrapping Flask creation inside `create_app(config_name)` lets us load different configurations (development, testing) and avoids circular imports.
2. **Blueprints (`Blueprint`):** Blueprints split routes into modular components (such as `students_bp` with `url_prefix="/api/students"`), registered inside `create_app()` via `app.register_blueprint()`.
3. **Environment-Based Config Classes:** Storing settings in `.env` and loading them with `python-dotenv` into Python classes (`DevelopmentConfig`, `TestingConfig`) keeps secrets out of source code.
4. **Clean Package Layout:** Separating `config.py`, `blueprints/`, and `run.py` keeps the API organized as features grow.
5. **Application in MFG-CP-03:** In `MFG-CP-03`, `create_app()` initializes SQLAlchemy and registers separate blueprints for `/api/v1/lots`, `/api/v1/production-orders`, `/api/v1/serials`, `/api/v1/shipments`, `/api/v1/trace`, and `/api/v1/recall-scope`.
