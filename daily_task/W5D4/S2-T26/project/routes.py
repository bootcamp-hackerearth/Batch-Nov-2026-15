from flask import Blueprint, jsonify, request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from database import SessionLocal
from models import Author, Book, Member

api = Blueprint("api", __name__)


def error(message, status):
    return jsonify({"error": message}), status


def required_text(data, key):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} is required and must be a non-empty string")
    return value.strip()


def author_json(author):
    return {
        "author_id": author.author_id,
        "name": author.name,
        "email": author.email,
        "books": [
            {"book_id": book.book_id, "title": book.title, "isbn": book.isbn}
            for book in author.books
        ]
    }


def book_json(book):
    return {
        "book_id": book.book_id,
        "title": book.title,
        "isbn": book.isbn,
        "author_id": book.author_id,
        "author_name": book.author.name
    }


def member_json(member):
    return {
        "member_id": member.member_id,
        "name": member.name,
        "email": member.email
    }


def get_json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValueError("request body must be a JSON object")
    return data


# -------------------- AUTHORS --------------------

@api.get("/authors")
def list_authors():
    with SessionLocal() as session:
        authors = session.scalars(select(Author).order_by(Author.author_id)).all()
        return jsonify([author_json(a) for a in authors])


@api.post("/authors")
def create_author():
    try:
        data = get_json_body()
        author = Author(name=required_text(data, "name"),
                        email=required_text(data, "email"))
        with SessionLocal() as session:
            session.add(author)
            session.commit()
            session.refresh(author)
            return jsonify(author_json(author)), 201
    except ValueError as exc:
        return error(str(exc), 422)
    except IntegrityError:
        return error("author email already exists", 409)


@api.get("/authors/<int:author_id>")
def get_author(author_id):
    with SessionLocal() as session:
        author = session.get(Author, author_id)
        if author is None:
            return error("author not found", 404)
        return jsonify(author_json(author))


@api.put("/authors/<int:author_id>")
def update_author(author_id):
    try:
        data = get_json_body()
        with SessionLocal() as session:
            author = session.get(Author, author_id)
            if author is None:
                return error("author not found", 404)
            if "name" in data:
                author.name = required_text(data, "name")
            if "email" in data:
                author.email = required_text(data, "email")
            session.commit()
            return jsonify(author_json(author))
    except ValueError as exc:
        return error(str(exc), 422)
    except IntegrityError:
        return error("author email already exists", 409)


@api.delete("/authors/<int:author_id>")
def delete_author(author_id):
    with SessionLocal() as session:
        author = session.get(Author, author_id)
        if author is None:
            return error("author not found", 404)
        session.delete(author)
        session.commit()
        return jsonify({"message": "author deleted"})


# -------------------- BOOKS --------------------

@api.get("/books")
def list_books():
    with SessionLocal() as session:
        books = session.scalars(select(Book).order_by(Book.book_id)).all()
        return jsonify([book_json(b) for b in books])


@api.post("/books")
def create_book():
    try:
        data = get_json_body()
        title = required_text(data, "title")
        isbn = required_text(data, "isbn")
        author_id = data.get("author_id")
        if not isinstance(author_id, int):
            raise ValueError("author_id must be an integer")
        with SessionLocal() as session:
            if session.get(Author, author_id) is None:
                return error("author not found", 404)
            book = Book(title=title, isbn=isbn, author_id=author_id)
            session.add(book)
            session.commit()
            session.refresh(book)
            return jsonify(book_json(book)), 201
    except ValueError as exc:
        return error(str(exc), 422)
    except IntegrityError:
        return error("book ISBN already exists", 409)


@api.get("/books/<int:book_id>")
def get_book(book_id):
    with SessionLocal() as session:
        book = session.get(Book, book_id)
        if book is None:
            return error("book not found", 404)
        return jsonify(book_json(book))


@api.put("/books/<int:book_id>")
def update_book(book_id):
    try:
        data = get_json_body()
        with SessionLocal() as session:
            book = session.get(Book, book_id)
            if book is None:
                return error("book not found", 404)
            if "title" in data:
                book.title = required_text(data, "title")
            if "isbn" in data:
                book.isbn = required_text(data, "isbn")
            if "author_id" in data:
                new_author_id = data["author_id"]
                if not isinstance(new_author_id, int):
                    raise ValueError("author_id must be an integer")
                if session.get(Author, new_author_id) is None:
                    return error("author not found", 404)
                book.author_id = new_author_id
            session.commit()
            return jsonify(book_json(book))
    except ValueError as exc:
        return error(str(exc), 422)
    except IntegrityError:
        return error("book ISBN already exists", 409)


@api.delete("/books/<int:book_id>")
def delete_book(book_id):
    with SessionLocal() as session:
        book = session.get(Book, book_id)
        if book is None:
            return error("book not found", 404)
        session.delete(book)
        session.commit()
        return jsonify({"message": "book deleted"})


# -------------------- MEMBERS --------------------

@api.get("/members")
def list_members():
    with SessionLocal() as session:
        members = session.scalars(select(Member).order_by(Member.member_id)).all()
        return jsonify([member_json(m) for m in members])


@api.post("/members")
def create_member():
    try:
        data = get_json_body()
        member = Member(name=required_text(data, "name"),
                        email=required_text(data, "email"))
        with SessionLocal() as session:
            session.add(member)
            session.commit()
            session.refresh(member)
            return jsonify(member_json(member)), 201
    except ValueError as exc:
        return error(str(exc), 422)
    except IntegrityError:
        return error("member email already exists", 409)


@api.get("/members/<int:member_id>")
def get_member(member_id):
    with SessionLocal() as session:
        member = session.get(Member, member_id)
        if member is None:
            return error("member not found", 404)
        return jsonify(member_json(member))


@api.put("/members/<int:member_id>")
def update_member(member_id):
    try:
        data = get_json_body()
        with SessionLocal() as session:
            member = session.get(Member, member_id)
            if member is None:
                return error("member not found", 404)
            if "name" in data:
                member.name = required_text(data, "name")
            if "email" in data:
                member.email = required_text(data, "email")
            session.commit()
            return jsonify(member_json(member))
    except ValueError as exc:
        return error(str(exc), 422)
    except IntegrityError:
        return error("member email already exists", 409)


@api.delete("/members/<int:member_id>")
def delete_member(member_id):
    with SessionLocal() as session:
        member = session.get(Member, member_id)
        if member is None:
            return error("member not found", 404)
        session.delete(member)
        session.commit()
        return jsonify({"message": "member deleted"})
