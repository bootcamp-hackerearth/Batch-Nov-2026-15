from flask import Flask, jsonify
from flask_cors import CORS


def create_app():
    app = Flask(__name__)

    # Enable CORS for all /api/* routes (allows frontend apps to call this API)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Register Blueprints
    from app.routes.items import items_bp
    app.register_blueprint(items_bp)

    # Centralized JSON Error Handlers
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"error": "Bad Request", "message": str(error)}), 400

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Not Found", "message": "The requested URL was not found."}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"error": "Method Not Allowed", "message": "HTTP method not permitted for this route."}), 405

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"error": "Internal Server Error", "message": "An unexpected error occurred."}), 500

    return app