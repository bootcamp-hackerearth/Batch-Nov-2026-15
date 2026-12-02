import os  # built-in module to read environment variables

# Project identity
PROJECT_NAME = "MFG-CP-03 Production Traceability"

# Settings loaded from environment with safe default fallbacks
APP_ENV = os.getenv("APP_ENV", "development")             # str: current mode
DB_PATH = os.getenv("DB_PATH", "traceability.db")         # str: local database file
MAX_TRACE_DEPTH = int(os.getenv("MAX_TRACE_DEPTH", "20")) # int: trace loop limit
SYNTHETIC_SEED = int(os.getenv("SYNTHETIC_SEED", "42"))   # int: seed for test data

# Allowed lot states in the factory (tuple cannot be modified accidentally)
ALLOWED_LOT_STATUSES = ("available", "hold", "released", "consumed")

# Quick check when running this file directly
if __name__ == "__main__":
    print(f"Loaded {PROJECT_NAME} ({APP_ENV})")
    print(f"DB: {DB_PATH} | Max Depth: {MAX_TRACE_DEPTH} | Seed: {SYNTHETIC_SEED}")