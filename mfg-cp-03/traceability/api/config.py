import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration."""

    SECRET_KEY = os.getenv("SECRET_KEY")


class DevelopmentConfig(Config):
    """Configuration for development."""

    DEBUG = os.getenv("FLASK_DEBUG", "True").lower() == "true"


class TestingConfig(Config):
    """Configuration for testing."""

    TESTING = True
    DEBUG = False


class ProductionConfig(Config):
    """Configuration for production."""

    DEBUG = False