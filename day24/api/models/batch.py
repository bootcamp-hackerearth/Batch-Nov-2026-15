from api.extensions import db

class Batch(db.Model):
    __tablename__ = "batches"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)

    trainees = db.relationship("Trainee", back_populates="batch", cascade="all, delete-orphan")

    def to_dict(self):
        return {"id": self.id, "name": self.name}
