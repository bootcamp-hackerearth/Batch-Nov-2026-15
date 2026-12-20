from api import create_app
from api.extensions import db
from api.models import Author, Book
from datetime import datetime


app = create_app()

with app.app_context():

    suffix = datetime.now().strftime("%H%M%S")

    # ==========================================
    # TASK 1: CREATE AUTHOR
    # ==========================================

    print("\n========== TASK 1: CREATE ==========")

    author = Author(
        name=f"Test Author {suffix}",
        country="India"
    )

    # Add author to session
    db.session.add(author)

    # Save changes permanently
    db.session.commit()

    print("Author created successfully!")
    print("Generated Author ID:", author.id)


    # ==========================================
    # TASK 2: UPDATE AUTHOR
    # ==========================================

    print("\n========== TASK 2: UPDATE ==========")

    # Fetch existing author
    fetched_author = db.session.get(Author, author.id)

    print("Before update:", fetched_author.country)

    # Change attribute directly
    fetched_author.country = "Japan"

    # No db.session.add() required
    db.session.commit()

    # Fresh query to verify update
    db.session.expire_all()

    updated_author = db.session.get(Author, author.id)

    print("After update:", updated_author.country)


    # ==========================================
    # EXTRA: DELETE AUTHOR
    # ==========================================

    print("\n========== DELETE AUTHOR ==========")

    db.session.delete(updated_author)

    db.session.commit()

    deleted_author = db.session.get(Author, author.id)

    print("Author after deletion:", deleted_author)


    # ==========================================
    # TASK 3A: CREATE AUTHOR AND BOOK
    # SAME TRANSACTION + COMMIT
    # ==========================================

    print("\n========== TASK 3A: ATOMIC COMMIT ==========")

    new_author = Author(
        name=f"Atomic Commit Author {suffix}",
        country="India"
    )

    new_book = Book(
        title=f"Atomic Commit Book {suffix}",
        published_year=2025,
        isbn=f"COMMIT{suffix}",
        author=new_author
    )

    # Add both objects to the same session
    db.session.add(new_author)
    db.session.add(new_book)

    # Send pending INSERT statements to database
    db.session.flush()

    print("Author ID:", new_author.id)
    print("Book ID:", new_book.id)

    # One final commit
    db.session.commit()

    # Verify both records
    committed_author = db.session.get(Author, new_author.id)
    committed_book = db.session.get(Book, new_book.id)

    print("Author exists:", committed_author is not None)
    print("Book exists:", committed_book is not None)


    # ==========================================
    # TASK 3B: CREATE AUTHOR AND BOOK
    # SAME TRANSACTION + ROLLBACK
    # ==========================================

    print("\n========== TASK 3B: ATOMIC ROLLBACK ==========")

    rollback_author = Author(
        name=f"Atomic Rollback Author {suffix}",
        country="India"
    )

    rollback_book = Book(
        title=f"Atomic Rollback Book {suffix}",
        published_year=2025,
        isbn=f"ROLLBACK{suffix}",
        author=rollback_author
    )

    # Add both objects
    db.session.add(rollback_author)
    db.session.add(rollback_book)

    # Generate IDs and execute pending INSERTs
    db.session.flush()

    author_id = rollback_author.id
    book_id = rollback_book.id

    print("Temporary Author ID:", author_id)
    print("Temporary Book ID:", book_id)

    # Undo both INSERT operations
    db.session.rollback()

    # Confirm neither record exists
    missing_author = db.session.get(Author, author_id)
    missing_book = db.session.get(Book, book_id)

    print("Author exists after rollback:", missing_author is not None)
    print("Book exists after rollback:", missing_book is not None)


    # ==========================================
    # FINAL SUMMARY
    # ==========================================

    print("\n========== FINAL SUMMARY ==========")

    print("CREATE: Successful")
    print("UPDATE: Successful")
    print("DELETE: Successful")
    print("ATOMIC COMMIT: Both records saved")
    print("ATOMIC ROLLBACK: Both records removed")

    db.session.remove()