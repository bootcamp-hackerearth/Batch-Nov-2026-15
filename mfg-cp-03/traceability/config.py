"""Settings (S1-T09). Defaults come from TDD section 19; override via environment or .env."""
import os

from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Database configuration
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://localhost/traceability"
)

# Serial configuration
SERIAL_PREFIX_LENGTH = int(
    os.environ.get("SERIAL_PREFIX_LENGTH", 4)
)

# Recall configuration
RECALL_MAX_DEPTH = int(
    os.environ.get("RECALL_MAX_DEPTH", 20)
)

# Trace configuration
TRACE_TIMEOUT_SECONDS = int(
    os.environ.get("TRACE_TIMEOUT_SECONDS", 300)
)