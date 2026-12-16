from app import create_app
from app.extensions import db
from app.models import Author, Book

app = create_app()

with app.app_context():

    try:
        author = Author(
            name="Day23 Transaction Author",
            country="India"
        )

        db.session.add(author)
        db.session.flush()

        book = Book(
            title="Transaction Test Book",
            published_year=2026,
            isbn="DAY23-TRANS-001",
            author_id=author.id,
            publisher="UST",
            price=300.00
        )

        db.session.add(book)
        db.session.commit()

        print("Author and Book created successfully!")
        print("Author ID:", author.id)
        print("Book ID:", book.id)

    except Exception as e:
        db.session.rollback()
        print("Transaction failed:", e)