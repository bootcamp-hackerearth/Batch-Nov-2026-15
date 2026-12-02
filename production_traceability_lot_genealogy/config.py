
import os
from dotenv import load_dotenv

load_dotenv()

# configuration setting from TDD Section 19

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://localhost/traceability"
)

SERIAL_PREFIX_LENGTH = int(
    os.getenv("SERIAL_PREFIX_LENGTH", 4)
)

RECALL_MAX_DEPTH = int(
    os.getenv("RECALL_MAX_DEPTH", 20)
)

TRACE_TIMEOUT_SECONDS = int(
    os.getenv("TRACE_TIMEOUT_SECONDS", 300)
)
