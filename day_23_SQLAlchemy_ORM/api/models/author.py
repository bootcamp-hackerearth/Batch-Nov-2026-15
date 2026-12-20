from api.extensions import db


# Original Day 19 SQL:
#
# CREATE TABLE authors (
#     id INT PRIMARY KEY AUTO_INCREMENT,
#     name VARCHAR(100) NOT NULL,
#     country VARCHAR(50)
# );


class Author(db.Model):

    __tablename__ = "authors"

    # INT PRIMARY KEY AUTO_INCREMENT
    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    # VARCHAR(100) NOT NULL
    name = db.Column(
        db.String(100),
        nullable=False
    )

    # VARCHAR(50)
    country = db.Column(
        db.String(50),
        nullable=True
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "country": self.country
        }