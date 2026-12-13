
from flask import Flask
from config import Config
from models import (
    db,
    Lot,
    ProductionOrder,
    Serial,
    GenealogyLink,
    Shipment,
    ShipmentLine
)

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

with app.app_context():
    db.create_all()
    print("Tables created successfully!")


@app.route("/")
def home():
    return "Production Traceability API is running!"


if __name__ == "__main__":
    app.run(debug=True)
