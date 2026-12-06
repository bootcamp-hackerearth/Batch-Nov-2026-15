import os
from pathlib import Path
from dotenv import load_dotenv

# Load the .env file from this folder
load_dotenv(Path(__file__).with_name(".env"))

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "sqlite:///traceability.db"
)

SERIAL_PREFIX_LENGTH = int(
    os.environ.get("SERIAL_PREFIX_LENGTH", 4)
)

RECALL_MAX_DEPTH = int(
    os.environ.get("RECALL_MAX_DEPTH", 20)
)

TRACE_TIMEOUT_SECONDS = int(
    os.environ.get("TRACE_TIMEOUT_SECONDS", 300)
)