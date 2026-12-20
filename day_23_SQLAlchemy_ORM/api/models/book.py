from api.extensions import db
from sqlalchemy.dialects.mysql import YEAR


class Book(db.Model):

    __tablename__ = "books"

    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    title = db.Column(
        db.String(200),
        nullable=False
    )

    published_year = db.Column(YEAR)

    isbn = db.Column(db.String(20))

    # Foreign key referencing authors.id
    author_id = db.Column(
        db.Integer,
        db.ForeignKey("authors.id")
    )

    # Many books belong to one author
    author = db.relationship(
        "Author",
        back_populates="books"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "published_year": self.published_year,
            "isbn": self.isbn,
            "author_id": self.author_id
        }