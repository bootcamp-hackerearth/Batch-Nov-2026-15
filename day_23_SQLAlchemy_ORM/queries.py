
from api import create_app
from api.extensions import db
from api.models import Author, Book

from sqlalchemy import select, func, and_, or_


app = create_app()


with app.app_context():

    # ==========================================
    # QUERY 1: COMPARISON FILTER
    # ==========================================

    print("\n========== QUERY 1: WHERE ==========")

    # Original SQL:
    # SELECT id, title, published_year
    # FROM books
    # WHERE published_year > 2015;

    stmt = select(
        Book.id,
        Book.title,
        Book.published_year
    ).where(Book.published_year > 2015)

    results = db.session.execute(stmt).all()

    for row in results:
        print(row)


    # ==========================================
    # QUERY 2: BETWEEN FILTER
    # ==========================================

    print("\n========== QUERY 2: BETWEEN ==========")

    # Original SQL:
    # SELECT id, title, published_year
    # FROM books
    # WHERE published_year BETWEEN 1940 AND 2023;

    stmt = select(
        Book.id,
        Book.title,
        Book.published_year
    ).where(
        Book.published_year.between(1940, 2023)
    )

    results = db.session.execute(stmt).all()

    for row in results:
        print(row)


    # ==========================================
    # QUERY 3: IN FILTER
    # ==========================================

    print("\n========== QUERY 3: IN ==========")

    # Original SQL:
    # SELECT id, title, author_id
    # FROM books
    # WHERE author_id IN (1, 2, 4);

    stmt = select(
        Book.id,
        Book.title,
        Book.author_id
    ).where(
        Book.author_id.in_([1, 2, 4])
    )

    results = db.session.execute(stmt).all()

    for row in results:
        print(row)


    # ==========================================
    # QUERY 4: LIKE FILTER
    # ==========================================

    print("\n========== QUERY 4: LIKE ==========")

    # Original SQL:
    # SELECT id, title, published_year
    # FROM books
    # WHERE title LIKE 'H%';

    stmt = select(
        Book.id,
        Book.title,
        Book.published_year
    ).where(
        Book.title.like("H%")
    )

    results = db.session.execute(stmt).all()

    for row in results:
        print(row)


    # ==========================================
    # QUERY 5: IS NULL FILTER
    # ==========================================

    print("\n========== QUERY 5: IS NULL ==========")

    # Original SQL:
    # SELECT id, title, publisher
    # FROM books
    # WHERE publisher IS NULL;

    stmt = select(
        Book.id,
        Book.title,
        Book.publisher
    ).where(
        Book.publisher.is_(None)
    )

    results = db.session.execute(stmt).all()

    for row in results:
        print(row)


    # ==========================================
    # QUERY 6: COMBINED AND / OR
    # ==========================================

    print("\n========== QUERY 6: AND / OR ==========")

    # Original SQL:
    # SELECT id, title, published_year, author_id
    # FROM books
    # WHERE (published_year > 2000 AND author_id = 2)
    # OR (published_year > 2000 AND author_id = 5);

    stmt = select(
        Book.id,
        Book.title,
        Book.published_year,
        Book.author_id
    ).where(
        or_(
            and_(
                Book.published_year > 2000,
                Book.author_id == 2
            ),
            and_(
                Book.published_year > 2000,
                Book.author_id == 5
            )
        )
    )

    results = db.session.execute(stmt).all()

    for row in results:
        print(row)


    # ==========================================
    # QUERY 7: ORDER BY + LIMIT + OFFSET
    # ==========================================

    print("\n========== QUERY 7: ORDER BY + LIMIT + OFFSET ==========")

    # Original SQL:
    # SELECT id, title, published_year
    # FROM books
    # ORDER BY published_year DESC
    # LIMIT 2 OFFSET 0;

    stmt = (
        select(
            Book.id,
            Book.title,
            Book.published_year
        )
        .order_by(Book.published_year.desc())
        .limit(2)
        .offset(0)
    )

    results = db.session.execute(stmt).all()

    for row in results:
        print(row)


    # ==========================================
    # QUERY 8: JOIN
    # ==========================================

    print("\n========== QUERY 8: JOIN ==========")

    # Original SQL:
    # SELECT books.title, authors.name
    # FROM books
    # JOIN authors
    # ON books.author_id = authors.id;

    stmt = (
        select(
            Book.title,
            Author.name
        )
        .join(
            Author,
            Book.author_id == Author.id
        )
    )

    results = db.session.execute(stmt).all()

    for title, author_name in results:
        print("Book:", title, "| Author:", author_name)


    # ==========================================
    # QUERY 9: GROUP BY + COUNT
    # ==========================================

    print("\n========== QUERY 9: GROUP BY ==========")

    # Original SQL:
    # SELECT author_id, COUNT(*) AS total_books
    # FROM books
    # GROUP BY author_id;

    stmt = (
        select(
            Book.author_id,
            func.count(Book.id).label("total_books")
        )
        .group_by(Book.author_id)
    )

    results = db.session.execute(stmt).all()

    for author_id, total_books in results:
        print(
            "Author ID:", author_id,
            "| Total Books:", total_books
        )


    # ==========================================
    # FINAL VERIFICATION
    # ==========================================

    print("\n========== FINAL VERIFICATION ==========")

    stmt = select(Book)

    books = db.session.execute(stmt).scalars().all()

    for book in books:
        print(book.to_dict() if hasattr(book, "to_dict") else {
            "id": book.id,
            "title": book.title,
            "published_year": book.published_year,
            "author_id": book.author_id
        })


    print("\nAll SQLAlchemy queries executed successfully!")

    db.session.remove()