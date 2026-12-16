
from flask import Flask, jsonify

from extensions import db, migrate
from routes.lot_routes import lot_bp
from models import Lot, GenealogyLink
from routes.production_routes import production_bp
from models import ProductionOrder
from routes.serial_routes import serial_bp
from models import Serial
from routes.shipment_routes import shipment_bp
from routes.hold_routes import hold_bp
from routes.trace_routes import trace_bp



def create_app(test_config=None):
    app = Flask(__name__)

    app.config.from_object("config.Config")

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    
    migrate.init_app(app, db)

    app.register_blueprint(lot_bp)
    
    app.register_blueprint(production_bp)
    
    app.register_blueprint(serial_bp)
    
    app.register_blueprint(shipment_bp)
    
    app.register_blueprint(hold_bp)
    
    app.register_blueprint(trace_bp)
    
    


    @app.route("/", methods=["GET"])
    def home():
        return jsonify({
            "message": "Production Traceability & Lot Genealogy API is running"
        }), 200

    with app.app_context():
        db.create_all()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
