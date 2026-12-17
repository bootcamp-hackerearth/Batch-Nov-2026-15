from api.extensions import db

class Trainee(db.Model):
    __tablename__ = "trainees"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), nullable=False, unique=True)
    score = db.Column(db.Integer, nullable=False)
    batch_id = db.Column(db.Integer, db.ForeignKey("batches.id", ondelete="RESTRICT"), nullable=False)

    batch = db.relationship("Batch", back_populates="trainees")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "score": self.score,
            "batch_id": self.batch_id
        }
