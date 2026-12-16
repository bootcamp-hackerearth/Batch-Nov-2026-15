from app.extensions import db

class Book(db.Model):
    __tablename__ = "books"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(250))
    published_year = db.Column(db.Integer, nullable=False)
    isbn = db.Column(db.String(20), unique=True, nullable=False)
    author_id = db.Column(
        db.Integer,
        db.ForeignKey("authors.id", ondelete="RESTRICT")
    )
    status = db.Column(db.String(20), default="unrated")
    publisher = db.Column(db.String(100))
    price = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    
    reviews = db.relationship("Review", back_populates="book")
    author = db.relationship("Author", back_populates="books")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "published_year": self.published_year,
            "isbn": self.isbn,
            "author_id": self.author_id,
            "status": self.status,
            "publisher": self.publisher,
            "price": float(self.price)
        }