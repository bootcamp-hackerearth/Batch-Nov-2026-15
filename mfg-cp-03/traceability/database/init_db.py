from traceability.database import Base, engine
from traceability.database import Lot, ProductionOrder


def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


if __name__ == "__main__":
    create_tables()