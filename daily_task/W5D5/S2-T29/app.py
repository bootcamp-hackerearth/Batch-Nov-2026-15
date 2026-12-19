from flask import Flask, jsonify
from flask_migrate import Migrate
from config import Config
from models import db, Book

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

migrate = Migrate(app, db)


@app.route("/")
def home():
    return jsonify({
        "message": "Flask-Migrate practice app is running"
    })


@app.route("/books")
def get_books():
    books = Book.query.all()

    return jsonify([
        {
            "id": book.id,
            "title": book.title,
            "author": book.author
        }
        for book in books
    ])


if __name__ == "__main__":
    app.run(debug=True)