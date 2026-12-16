from app.extensions import db

# Original SQL:
# CREATE TABLE authors (
#     id INT NOT NULL AUTO_INCREMENT,
#     name VARCHAR(100) NOT NULL,
#     country VARCHAR(50) DEFAULT NULL,
#     mentor_id INT DEFAULT NULL,
#     PRIMARY KEY (id),
#     KEY mentor_id (mentor_id),
#     FOREIGN KEY (mentor_id) REFERENCES authors(id)
#         ON DELETE SET NULL
# );
class Author(db.Model):
    __tablename__ = "authors"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    country = db.Column(db.String(50))
    mentor_id = db.Column(
        db.Integer,
        db.ForeignKey("authors.id", ondelete="SET NULL")
    )

    books = db.relationship("Book", back_populates="author")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "country": self.country,
            "mentor_id": self.mentor_id
        }