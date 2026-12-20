
class Config:

    SQLALCHEMY_DATABASE_URI = (
        "mysql+pymysql://root:sqlcocomelon2026@localhost:3306/day_24_db"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False


class TestConfig:
    TESTING = True
    SQLALCHEMY_DATABASE_URI = (
        "mysql+pymysql://root:sqlcocomelon2026@localhost:3306/day_24_test_db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
