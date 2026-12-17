from app import create_app
from app.extensions import db
from app.models import Author, Book
from sqlalchemy import select, func

app = create_app()

with app.app_context():

    # Query 1: Display All Authors
    print("\n--- Query 1: Display All Authors ---")

    stmt = select(Author)
    authors = db.session.execute(stmt).scalars().all()

    for author in authors:
        print(author.to_dict())

    # Query 2: Authors from United Kingdom
    print("\n--- Query 2: Authors from United Kingdom ---")

    stmt = select(Author).where(
        Author.country == "United Kingdom"
    )

    authors = db.session.execute(stmt).scalars().all()

    for author in authors:
        print(author.to_dict())

    # Query 3: Books Ordered by Price
    print("\n--- Query 3: Books Ordered by Price ---")

    stmt = select(Book).order_by(
        Book.price.desc()
    ).limit(3).offset(0)

    books = db.session.execute(stmt).scalars().all()

    for book in books:
        print(book.to_dict())

    # Query 4: Books with Author Names
    print("\n--- Query 4: Books with Author Names ---")

    stmt = select(
        Book.title,
        Author.name
    ).join(
        Author, Book.author_id == Author.id
    )

    results = db.session.execute(stmt).all()

    for title, author_name in results:
        print("Book:", title, "| Author:", author_name)

    # Query 5: Number of Books per Author
    print("\n--- Query 5: Number of Books per Author ---")

    stmt = select(
        Author.name,
        func.count(Book.id).label("book_count")
    ).join(
        Book, Author.id == Book.author_id
    ).group_by(
        Author.id, Author.name
    )

    results = db.session.execute(stmt).all()

    for author_name, book_count in results:
        print("Author:", author_name, "| Books:", book_count)

    # Query 6: Get Author by ID
    print("\n--- Query 6: Get Author by ID ---")

    author = db.session.get(Author, 9999)

    if author is None:
        print("Author not found")
    else:
        print(author.to_dict())