
from datetime import datetime
from extensions import db


class Trainee(db.Model):

    __tablename__ = "trainees"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(100),
        nullable=False
    )

    score = db.Column(
        db.Integer,
        nullable=False
    )

    joined = db.Column(
        db.DateTime,
        default=datetime.now,
        nullable=False
    )

    def to_dict(self):

        return {
            "id": self.id,
            "name": self.name,
            "score": self.score,
            "joined": self.joined.isoformat()
        }
