import os
from dotenv import load_dotenv

# Load variables from .env into os.environ
load_dotenv()


class Config:
    APP_NAME = os.getenv("APP_NAME", "Flask App")
    APP_ENV = os.getenv("APP_ENV", "development")
    SECRET_KEY = os.getenv("SECRET_KEY", "fallback-secret")
    DEBUG = False
    TESTING = False


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True