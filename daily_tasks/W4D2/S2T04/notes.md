# S2-T04: Flask App Factory, Blueprints & Environment Config — Study Notes

* **Project:** MFG-CP-03 (Production Traceability & Lot Genealogy)
* **Day / Ref:** W4D2 (Day 17) — `day17-blueprints-config`
* **Date:** 09-12-2026

---

## 1. Core Concept in 4 Simple Points

1. **Why we move beyond a single `app.py`:** Putting all routes, models, and config in one file gets messy fast and causes circular import errors as the API grows.
2. **The App Factory (`create_app()`):** Instead of creating `app = Flask(__name__)` at the top of a file, we wrap it inside a function `create_app()`. This lets us spin up separate app instances for development, production, and `pytest` testing.
3. **Blueprints:** Modular containers for grouping related routes (e.g., `lots_bp` for `/api/v1/lots`, `orders_bp` for `/api/v1/orders`). Each Blueprint lives in its own file and gets registered inside `create_app()`.
4. **Environment Configuration (`.env`):** Keeps secrets (like database passwords and `SECRET_KEY`) and environment-specific settings out of source code so they are never accidentally pushed to GitHub.

---

## 2. Key Terms & Flask Building Blocks

| Term / Feature | What It Does |
| :--- | :--- |
| `create_app(config_class)` | Factory function that creates, configures, and returns a Flask `app` instance. |
| `Blueprint("lots", __name__, url_prefix="/api/v1/lots")` | Groups related routes into a reusable module with a shared URL prefix. |
| `app.register_blueprint(lots_bp)` | Attaches a Blueprint's routes to the Flask app inside `create_app()`. |
| `python-dotenv` (`load_dotenv()`) | Reads key-value pairs from a local `.env` file into `os.environ`. |
| `Config` class (`app.config.from_object(...)`) | Centralizes settings like `DEBUG`, `SQLALCHEMY_DATABASE_URI`, and `SECRET_KEY`. |
| `.gitignore` + `.env.example` | `.env` is ignored by Git (never committed); `.env.example` is committed with placeholder values so teammates know what variables are needed. |

---

## 3. Recommended Folder Structure

```text
W4D2/
├── .env                  # Local secrets (in .gitignore)
├── .env.example          # Safe template committed to Git
├── config.py             # Config classes (Development, Testing)
├── run.py                # Entry point that calls create_app()
└── app/
    ├── __init__.py       # Contains create_app() and registers blueprints
    └── routes/
        ├── health.py     # /api/health blueprint
        └── items.py      # /api/items blueprint
```

---

## 4. Practical Application in MFG-CP-03

Instead of cramming all 10 MFG-CP-03 endpoints into one file, Blueprints split the API cleanly by domain:

* **`lots_bp` (`/api/v1/lots`):** Receive lot, split lot, merge lots, hold/release lot.
* **`production_bp` (`/api/v1/orders`):** Create production orders, record consumption.
* **`trace_bp` (`/api/v1/trace`):** Backward trace, forward trace, and recall scope calculation.
*