import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sqlalchemy import Integer, String, create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from traceability.db.database import DATABASE_URL

LIBRARY_DB_URL = DATABASE_URL.rsplit("/", 1)[0] + "/library_db"
lib_engine = create_engine(LIBRARY_DB_URL, echo=False, pool_pre_ping=True)
LibSession = sessionmaker(bind=lib_engine, autoflush=False, autocommit=False)

class LibBase(DeclarativeBase):
    pass

class Book(LibBase):
    __tablename__ = "books"
    book_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    isbn: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    author: Mapped[str] = mapped_column(String(120), nullable=False)
    published_year: Mapped[int] = mapped_column(Integer, nullable=False)
    total_copies: Mapped[int] = mapped_column(Integer, nullable=False)
    available_copies: Mapped[int] = mapped_column(Integer, nullable=False)

def run_orm_crud_demo() -> None:
    test_isbn = "978-9999999999"
    with LibSession() as session:
        existing = session.scalar(select(Book).where(Book.isbn == test_isbn))
        if existing:
            session.delete(existing)
            session.commit()
        new_book = Book(isbn=test_isbn, title="SQLAlchemy 2.0 in Practice", author="Rajnish Kumar", published_year=2026, total_copies=5, available_copies=5)
        session.add(new_book)
        session.commit()
        session.refresh(new_book)
        print(f"[CREATE] book_id={new_book.book_id}, available={new_book.available_copies}")
        fetched = session.get(Book, new_book.book_id)
        print(f"[READ]   ISBN={fetched.isbn}, author='{fetched.author}'")
        fetched.available_copies -= 1
        session.commit()
        print(f"[UPDATE] available_copies -> {fetched.available_copies}")
        session.add(Book(isbn=test_isbn, title="Dup", author="Test", published_year=2026, total_copies=1, available_copies=1))
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            print("[ROLLBACK] Caught duplicate ISBN IntegrityError")
        session.delete(fetched)
        session.commit()
        print(f"[DELETE] Removed demo book_id={new_book.book_id}")

if __name__ == "__main__":
    run_orm_crud_demo()

