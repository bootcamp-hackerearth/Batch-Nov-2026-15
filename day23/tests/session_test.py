from app import create_app
from app.extensions import db
from app.models import Author, Book

app = create_app()

with app.app_context():

    author = Author(
        name="Rollback Test Author",
        country="India"
    )

    db.session.add(author)
    db.session.flush()

    book = Book(
        title="Rollback Test Book",
        published_year=2026,
        isbn="DAY23-ROLLBACK-001",
        author_id=author.id,
        publisher="UST",
        price=250.00
    )

    db.session.add(book)

    print("Before rollback:")
    print("Author ID:", author.id)

    db.session.rollback()

    author_check = Author.query.filter_by(
        name="Rollback Test Author"
    ).first()

    book_check = Book.query.filter_by(
        isbn="DAY23-ROLLBACK-001"
    ).first()

    print("\nAfter rollback:")
    print("Author exists:", author_check is not None)
    print("Book exists:", book_check is not None)