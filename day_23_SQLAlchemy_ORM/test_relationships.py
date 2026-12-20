from api import create_app
from api.extensions import db
from api.models import Author, Book
from sqlalchemy.orm import joinedload
from sqlalchemy import event


app = create_app()

with app.app_context():

    query_count = {"count": 0}

    def count_queries(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("SELECT"):
            query_count["count"] += 1

    event.listen(
        db.engine,
        "before_cursor_execute",
        count_queries
    )

    # ---------------------------------
    # PART 1: N+1 PROBLEM
    # ---------------------------------

    query_count["count"] = 0

    print("\n--- WITHOUT JOINEDLOAD ---")

    authors = Author.query.all()

    for author in authors:
        print(author.name, "Book count:", len(author.books))

    n_plus_one_count = query_count["count"]

    # SQL statements observed: 3
    # 1 query for authors + 2 queries for their books

    print("Total SELECT statements:", n_plus_one_count)

    # ---------------------------------
    # PART 2: FIX USING JOINEDLOAD
    # ---------------------------------

    db.session.expire_all()

    query_count["count"] = 0

    print("\n--- WITH JOINEDLOAD ---")

    authors = Author.query.options(
        joinedload(Author.books)
    ).all()

    for author in authors:
        print(author.name, "Book count:", len(author.books))

    joinedload_count = query_count["count"]

    # SQL statements observed: 1
    # Authors and books fetched using one JOIN query

    print("Total SELECT statements:", joinedload_count)

    event.remove(
        db.engine,
        "before_cursor_execute",
        count_queries
    )

    print("\n--- COMPARISON ---")
    print("Without joinedload:", n_plus_one_count)
    print("With joinedload:", joinedload_count)
    