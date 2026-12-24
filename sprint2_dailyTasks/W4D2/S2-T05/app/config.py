
import os

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "default-secret")

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

class TestingConfig(Config):
    TESTING = True
