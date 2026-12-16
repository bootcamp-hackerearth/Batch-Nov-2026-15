import os
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError

load_dotenv()

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Author(db.Model):
    __tablename__ = "authors"

    author_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    books = db.relationship("Book", back_populates="author", cascade="all, delete-orphan")

    def to_dict(self, include_books=False):
        data = {"author_id": self.author_id, "name": self.name}
        if include_books:
            data["books"] = [b.to_dict() for b in self.books]
        return data


class Book(db.Model):
    __tablename__ = "books"

    book_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False)
    isbn = db.Column(db.String(32), nullable=False, unique=True)
    available_copies = db.Column(db.Integer, nullable=False, default=1)
    author_id = db.Column(db.Integer, db.ForeignKey("authors.author_id"), nullable=False)

    author = db.relationship("Author", back_populates="books")

    def to_dict(self):
        return {
            "book_id": self.book_id,
            "title": self.title,
            "isbn": self.isbn,
            "available_copies": self.available_copies,
            "author_id": self.author_id,
            "author_name": self.author.name if self.author else None,
        }


class Member(db.Model):
    __tablename__ = "members"

    member_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), nullable=False, unique=True)
    status = db.Column(db.String(20), nullable=False, default="active")

    def to_dict(self):
        return {
            "member_id": self.member_id,
            "full_name": self.full_name,
            "email": self.email,
            "status": self.status,
        }


with app.app_context():
    db.create_all()


# Authors CRUD
@app.route("/api/authors", methods=["GET"])
def list_authors():
    authors = Author.query.order_by(Author.author_id.asc()).all()
    return jsonify([a.to_dict(include_books=True) for a in authors]), 200


@app.route("/api/authors", methods=["POST"])
def create_author():
    data = request.get_json(silent=True) or {}
    if not data.get("name"):
        return jsonify({"error": "Field 'name' is required"}), 422
    author = Author(name=data["name"])
    db.session.add(author)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Author already exists"}), 409
    return jsonify(author.to_dict()), 201


# Books CRUD
@app.route("/api/books", methods=["GET"])
def list_books():
    books = Book.query.order_by(Book.book_id.asc()).all()
    return jsonify([b.to_dict() for b in books]), 200


@app.route("/api/books/<int:book_id>", methods=["GET"])
def get_book(book_id):
    book = db.session.get(Book, book_id)
    if not book:
        return jsonify({"error": "Book not found"}), 404
    return jsonify(book.to_dict()), 200


@app.route("/api/books", methods=["POST"])
def create_book():
    data = request.get_json(silent=True) or {}
    required = ("title", "isbn", "author_id")
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 422
    if not db.session.get(Author, data["author_id"]):
        return jsonify({"error": "Author not found"}), 404

    book = Book(
        title=data["title"],
        isbn=data["isbn"],
        author_id=data["author_id"],
        available_copies=data.get("available_copies", 1),
    )
    db.session.add(book)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Duplicate ISBN"}), 409
    return jsonify(book.to_dict()), 201


@app.route("/api/books/<int:book_id>", methods=["PATCH"])
def update_book(book_id):
    book = db.session.get(Book, book_id)
    if not book:
        return jsonify({"error": "Book not found"}), 404
    data = request.get_json(silent=True) or {}
    if "title" in data:
        book.title = data["title"]
    if "available_copies" in data:
        book.available_copies = data["available_copies"]
    db.session.commit()
    return jsonify(book.to_dict()), 200


@app.route("/api/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    book = db.session.get(Book, book_id)
    if not book:
        return jsonify({"error": "Book not found"}), 404
    db.session.delete(book)
    db.session.commit()
    return jsonify({"deleted": book_id}), 200


# Members CRUD
@app.route("/api/members", methods=["GET"])
def list_members():
    members = Member.query.order_by(Member.member_id.asc()).all()
    return jsonify([m.to_dict() for m in members]), 200


@app.route("/api/members", methods=["POST"])
def create_member():
    data = request.get_json(silent=True) or {}
    if not data.get("full_name") or not data.get("email"):
        return jsonify({"error": "Fields 'full_name' and 'email' are required"}), 422
    member = Member(
        full_name=data["full_name"],
        email=data["email"],
        status=data.get("status", "active"),
    )
    db.session.add(member)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Email already registered"}), 409
    return jsonify(member.to_dict()), 201


@app.route("/api/members/<int:member_id>", methods=["PATCH"])
def update_member(member_id):
    member = db.session.get(Member, member_id)
    if not member:
        return jsonify({"error": "Member not found"}), 404
    data = request.get_json(silent=True) or {}
    if "status" in data:
        member.status = data["status"]
    db.session.commit()
    return jsonify(member.to_dict()), 200


if __name__ == "__main__":
    app.run(debug=True)