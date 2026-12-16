from . import db


class Author(db.Model):

    __tablename__ = "authors"

    author_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    books = db.relationship(
        "Book",
        back_populates="author",
        cascade="all, delete-orphan"
    )