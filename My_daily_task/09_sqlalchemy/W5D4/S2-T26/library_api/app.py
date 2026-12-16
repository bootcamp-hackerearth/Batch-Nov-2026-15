from flask import Flask, request, jsonify
from sqlalchemy.exc import IntegrityError

from models import db
from models.author import Author
from models.book import Book
from models.member import Member


app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = (
    "mysql+pymysql://root:sqlcocomelon2026@localhost/library_db"
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


with app.app_context():
    db.create_all()


# ---------------- AUTHORS ----------------

@app.route("/api/authors", methods=["POST"])
def create_author():

    data = request.get_json()

    if not data or not data.get("name") or not data.get("email"):
        return jsonify({"error": "Name and email are required"}), 400

    author = Author(
        name=data["name"],
        email=data["email"]
    )

    db.session.add(author)
    db.session.commit()

    return jsonify({
        "message": "Author created successfully",
        "author_id": author.author_id
    }), 201


@app.route("/api/authors", methods=["GET"])
def get_authors():

    authors = Author.query.all()

    return jsonify([
        {
            "author_id": a.author_id,
            "name": a.name,
            "email": a.email,
            "books": [
                {
                    "book_id": b.book_id,
                    "title": b.title,
                    "genre": b.genre
                }
                for b in a.books
            ]
        }
        for a in authors
    ]), 200


@app.route("/api/authors/<int:author_id>", methods=["GET"])
def get_author(author_id):

    author = db.session.get(Author, author_id)

    if not author:
        return jsonify({"error": "Author not found"}), 404

    return jsonify({
        "author_id": author.author_id,
        "name": author.name,
        "email": author.email
    }), 200


@app.route("/api/authors/<int:author_id>", methods=["PUT"])
def update_author(author_id):

    author = db.session.get(Author, author_id)

    if not author:
        return jsonify({"error": "Author not found"}), 404

    data = request.get_json()

    if not data:
        return jsonify({"error": "JSON data required"}), 400

    if "name" in data:
        author.name = data["name"]

    if "email" in data:
        author.email = data["email"]

    db.session.commit()

    return jsonify({"message": "Author updated successfully"}), 200


@app.route("/api/authors/<int:author_id>", methods=["DELETE"])
def delete_author(author_id):

    author = db.session.get(Author, author_id)

    if not author:
        return jsonify({"error": "Author not found"}), 404

    db.session.delete(author)
    db.session.commit()

    return jsonify({"message": "Author deleted successfully"}), 200


# ---------------- BOOKS ----------------

@app.route("/api/books", methods=["POST"])
def add_book():
    data = request.get_json()

    required_fields = ["title", "isbn", "author_id"]

    if not data or not all(data.get(field) for field in required_fields):
        return jsonify({"error": "Title, ISBN and author_id are required"}), 400

    author = db.session.get(Author, data["author_id"])

    if not author:
        return jsonify({"error": "Author not found"}), 404

    book = Book(
        title=data["title"],
        isbn=data["isbn"],
        genre=data.get("genre", "General"),
        published_year=data.get("published_year"),
        available_copies=data.get("available_copies", 1),
        author_id=data["author_id"]
    )

    db.session.add(book)
    db.session.commit()

    return jsonify({
        "message": "Book added successfully",
        "book_id": book.book_id,
        "title": book.title,
        "isbn": book.isbn,
        "genre": book.genre,
        "author_id": book.author_id
    }), 201


@app.route("/api/books", methods=["GET"])
def get_books():

    books = Book.query.all()

    return jsonify([
        {
            "book_id": b.book_id,
            "title": b.title,
            "genre": b.genre,
            "author_id": b.author_id,
            "author_name": b.author.name
        }
        for b in books
    ]), 200


@app.route("/api/books/<int:book_id>", methods=["GET"])
def get_book(book_id):

    book = db.session.get(Book, book_id)

    if not book:
        return jsonify({"error": "Book not found"}), 404

    return jsonify({
        "book_id": book.book_id,
        "title": book.title,
        "genre": book.genre,
        "author_id": book.author_id
    }), 200


@app.route("/api/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):

    book = db.session.get(Book, book_id)

    if not book:
        return jsonify({"error": "Book not found"}), 404

    data = request.get_json()

    if not data:
        return jsonify({"error": "JSON data required"}), 400

    if "title" in data:
        book.title = data["title"]

    if "genre" in data:
        book.genre = data["genre"]

    if "author_id" in data:
        author = db.session.get(Author, data["author_id"])

        if not author:
            return jsonify({"error": "Author not found"}), 404

        book.author_id = author.author_id

    db.session.commit()

    return jsonify({"message": "Book updated successfully"}), 200


@app.route("/api/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):

    book = db.session.get(Book, book_id)

    if not book:
        return jsonify({"error": "Book not found"}), 404

    db.session.delete(book)
    db.session.commit()

    return jsonify({"message": "Book deleted successfully"}), 200


# ---------------- MEMBERS ----------------

@app.route("/api/members", methods=["POST"])
def create_member():

    data = request.get_json()

    if not data or not data.get("name") or not data.get("email"):
        return jsonify({"error": "Name and email are required"}), 400

    member = Member(
        name=data["name"],
        email=data["email"]
    )

    db.session.add(member)
    db.session.commit()

    return jsonify({
        "message": "Member created successfully",
        "member_id": member.member_id
    }), 201


@app.route("/api/members", methods=["GET"])
def get_members():

    members = Member.query.all()

    return jsonify([
        {
            "member_id": m.member_id,
            "name": m.name,
            "email": m.email
        }
        for m in members
    ]), 200


@app.route("/api/members/<int:member_id>", methods=["GET"])
def get_member(member_id):

    member = db.session.get(Member, member_id)

    if not member:
        return jsonify({"error": "Member not found"}), 404

    return jsonify({
        "member_id": member.member_id,
        "name": member.name,
        "email": member.email
    }), 200


@app.route("/api/members/<int:member_id>", methods=["PUT"])
def update_member(member_id):

    member = db.session.get(Member, member_id)

    if not member:
        return jsonify({"error": "Member not found"}), 404

    data = request.get_json()

    if not data:
        return jsonify({"error": "JSON data required"}), 400

    if "name" in data:
        member.name = data["name"]

    if "email" in data:
        member.email = data["email"]

    db.session.commit()

    return jsonify({"message": "Member updated successfully"}), 200


@app.route("/api/members/<int:member_id>", methods=["DELETE"])
def delete_member(member_id):

    member = db.session.get(Member, member_id)

    if not member:
        return jsonify({"error": "Member not found"}), 404

    db.session.delete(member)
    db.session.commit()

    return jsonify({"message": "Member deleted successfully"}), 200


if __name__ == "__main__":
    app.run(debug=True)