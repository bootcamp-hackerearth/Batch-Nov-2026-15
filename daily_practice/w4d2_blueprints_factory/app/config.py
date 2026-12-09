import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class BaseConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "fallback-secret-key")
    APP_NAME = os.getenv("APP_NAME", "Flask Blueprint App")
    TESTING = False
    DEBUG = False


class DevelopmentConfig(BaseConfig):
    ENV_NAME = "development"
    DEBUG = True


class TestingConfig(BaseConfig):
    ENV_NAME = "testing"
    TESTING = True


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
}
