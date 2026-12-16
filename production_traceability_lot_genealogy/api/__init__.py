from flask import Flask, jsonify
from flask_cors import CORS
from flask_migrate import Migrate

from config import DevelopmentConfig
from db.models import db

migrate = Migrate()


def create_app(config_class=DevelopmentConfig) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    from api.routes.health import health_bp
    from api.routes.lots import lots_bp
    from api.routes.production_orders import po_bp
    from api.routes.holds import holds_bp
    from api.routes.shipments import shipments_bp
    from api.routes.serials import serials_bp
    from api.routes.trace import trace_bp

    app.register_blueprint(health_bp)
    app.register_blueprint(lots_bp)
    app.register_blueprint(po_bp)
    app.register_blueprint(holds_bp)
    app.register_blueprint(shipments_bp)
    app.register_blueprint(serials_bp)
    app.register_blueprint(trace_bp)

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"error": "Bad Request", "message": str(error)}), 400

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Not Found", "message": "The requested URL was not found."}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"error": "Method Not Allowed", "message": "HTTP method not permitted."}), 405

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"error": "Internal Server Error", "message": "An unexpected error occurred."}), 500

    return app