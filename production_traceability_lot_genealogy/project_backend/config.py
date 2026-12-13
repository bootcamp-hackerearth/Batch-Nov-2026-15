class Config:
    SQLALCHEMY_DATABASE_URI = (
        "mysql+pymysql://root:sqlcocomelon2026@localhost/production_traceability"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False