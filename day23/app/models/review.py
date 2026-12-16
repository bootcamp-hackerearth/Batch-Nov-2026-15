from app.extensions import db

class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey("books.id"))
    rating = db.Column(db.Integer)

    book = db.relationship("Book", back_populates="reviews")

    def to_dict(self):
        return {
            "id": self.id,
            "book_id": self.book_id,
            "rating": self.rating
        }