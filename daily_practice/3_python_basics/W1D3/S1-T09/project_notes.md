# W1D3 — Project Configuration Notes (`S1-T09`)

## Why `config.py` and `.env` Are Needed
- **Single Place for Settings:** Instead of repeating database paths or limits across multiple `.py` files, `traceability/config.py` stores them in one place.
- **Safe Secrets with `.env`:** Real passwords or local paths stay in `.env` (which `.gitignore` blocks from GitHub), while `.env.example` shows teammates which keys are needed.
- **Fallback Defaults:** Using `os.getenv("KEY", "default")` ensures the project runs smoothly even if a `.env` file has not been created yet.

## Key Settings Configured for `MFG-CP-03`
- `DB_PATH`: Local SQLite database filename (`traceability.db`).
- `MAX_TRACE_DEPTH`: Maximum levels for backward/forward trace loops (`20`).
- `SYNTHETIC_SEED`: Fixed random seed (`42`) for repeatable test data.
- `ALLOWED_LOT_STATUSES`: Tuple of valid lot states (`available`, `hold`, `released`, `consumed`).