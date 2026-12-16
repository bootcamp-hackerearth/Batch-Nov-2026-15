from app import create_app
from app.models import Author, Book
from sqlalchemy.orm import joinedload

app = create_app()

with app.app_context():

    print("\n--- Two-Level Eager Loading ---")

    authors = Author.query.options(
        joinedload(Author.books).joinedload(Book.reviews)
    ).all()

    for author in authors:
        print("\nAuthor:", author.name)

        for book in author.books:
            print("  Book:", book.title)

            for review in book.reviews:
                print("    Rating:", review.rating)