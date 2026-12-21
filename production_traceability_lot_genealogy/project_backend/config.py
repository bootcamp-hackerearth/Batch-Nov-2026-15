
import os
from dotenv import load_dotenv

load_dotenv()


class Config:

    SECRET_KEY = os.getenv("SECRET_KEY")

    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SERIAL_PREFIX_LENGTH = int(
        os.getenv("SERIAL_PREFIX_LENGTH", 4)
    )

    RECALL_MAX_DEPTH = int(
        os.getenv("RECALL_MAX_DEPTH", 20)
    )

    TRACE_TIMEOUT_SECONDS = int(
        os.getenv("TRACE_TIMEOUT_SECONDS", 300)
    )
