
import os


# Base Configuration
class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "dev-secret-key-change-in-production"
    )

    DATABASE_URL = os.environ.get(
        "DATABASE_URL",
        "sqlite:///development.db"
    )


# Development Configuration
class DevelopmentConfig(Config):
    DEBUG = True


# Testing Configuration
class TestConfig(Config):
    TESTING = True
    DATABASE_URL = "sqlite:///:memory:"


# Production Configuration
class ProductionConfig(Config):
    DEBUG = False
