import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    APP_NAME = os.getenv("APP_NAME", "MFG-CP-03 Traceability API")
    APP_ENV = os.getenv("APP_ENV", "development")
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-fallback-secret")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SERIAL_PREFIX_LENGTH = int(os.getenv("SERIAL_PREFIX_LENGTH", "4"))
    RECALL_MAX_DEPTH = int(os.getenv("RECALL_MAX_DEPTH", "20"))
    TRACE_TIMEOUT_SECONDS = int(os.getenv("TRACE_TIMEOUT_SECONDS", "300"))


class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")


class TestingConfig(Config):
    APP_ENV = "testing"
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"