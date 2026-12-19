from flask import Flask, jsonify
from config import DATABASE_URL
from database import Base, engine
from routes import api


def create_app():
    app = Flask(__name__)
    app.config["JSON_SORT_KEYS"] = False

    # Import models before create_all so SQLAlchemy knows every table.
    import models  # noqa: F401
    Base.metadata.create_all(bind=engine)

    app.register_blueprint(api, url_prefix="/api")

    @app.get("/")
    def home():
        return jsonify({
            "message": "SQLAlchemy CRUD API is running",
            "database": "MySQL",
            "endpoints": [
                "GET/POST /api/authors",
                "GET/PUT/DELETE /api/authors/<author_id>",
                "GET/POST /api/books",
                "GET/PUT/DELETE /api/books/<book_id>",
                "GET/POST /api/members",
                "GET/PUT/DELETE /api/members/<member_id>"
            ]
        })

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
