import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT_DIR / ".env")
except ImportError:
    pass

PROJECT_NAME: str = "MFG-CP-03 Production Traceability"

# Required Sprint 1 rubric keys with safe type conversions and defaults
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///traceability.db")
SERIAL_PREFIX_LENGTH: int = int(os.getenv("SERIAL_PREFIX_LENGTH", "4"))
RECALL_MAX_DEPTH: int = int(os.getenv("RECALL_MAX_DEPTH", "20"))
TRACE_TIMEOUT_SECONDS: int = int(os.getenv("TRACE_TIMEOUT_SECONDS", "300"))

# Runtime flags and backward-compatible aliases
APP_ENV: str = os.getenv("APP_ENV", "development")
SYNTHETIC_SEED: int = int(os.getenv("SYNTHETIC_SEED", "42"))
DB_PATH: str = os.getenv("DB_PATH", "traceability.db")
MAX_TRACE_DEPTH: int = RECALL_MAX_DEPTH

ALLOWED_LOT_STATUSES: tuple[str, ...] = ("available", "hold", "released", "consumed")

if __name__ == "__main__":
    print(f"Loaded {PROJECT_NAME} ({APP_ENV})")
    print(
        f"DB: {DATABASE_URL} | Prefix Len: {SERIAL_PREFIX_LENGTH} | "
        f"Max Depth: {RECALL_MAX_DEPTH} | Timeout: {TRACE_TIMEOUT_SECONDS}s"
    )