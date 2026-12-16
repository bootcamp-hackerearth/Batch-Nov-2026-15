
from flask import Flask, jsonify
from flask_cors import CORS
from .config import DevelopmentConfig 
from .lots import lots_bp
from .production_orders import production_orders_bp
from .shipments import shipments_bp
from .serials import serials_bp
from .trace import trace_bp
from .recall import recall_bp

def create_app(config_class=DevelopmentConfig):
    """Create and configure the Flask application."""
    app = Flask(__name__)

    app.config.from_object(config_class)

    CORS(app, origins=["http://localhost:5001"])



    # Register Blueprints 
    app.register_blueprint(lots_bp)
    app.register_blueprint(production_orders_bp)
    app.register_blueprint(serials_bp)
    app.register_blueprint(shipments_bp)
    app.register_blueprint(trace_bp)
    app.register_blueprint(recall_bp)
    
    # Handle bad requests
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            "error": "Bad request"
        }), 400

    # Handle missing resources
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "error": "Resource not found"
        }), 404

    # Handle unsupported HTTP methods
    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            "error": "Method not allowed"
        }), 405

    # Handle internal server errors
    @app.errorhandler(500)
    def internal_server_error(error):
        return jsonify({
            "error": "Internal server error"
        }), 500

    return app
