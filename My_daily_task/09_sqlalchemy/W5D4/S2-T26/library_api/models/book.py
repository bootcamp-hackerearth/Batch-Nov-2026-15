from . import db


class Book(db.Model):
    __tablename__ = "books"

    book_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(150), nullable=False)
    isbn = db.Column(db.String(20), unique=True, nullable=False)
    published_year = db.Column(db.Integer, nullable=True)
    available_copies = db.Column(db.Integer, nullable=False, default=1)
    genre = db.Column(db.String(100), nullable=False, default="General")

    author_id = db.Column(
        db.Integer,
        db.ForeignKey("authors.author_id"),
        nullable=False
    )

    author = db.relationship("Author", back_populates="books")