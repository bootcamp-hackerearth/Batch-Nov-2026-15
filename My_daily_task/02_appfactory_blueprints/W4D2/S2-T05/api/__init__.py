
from flask import Flask
from api.students import students_bp

def create_app():
    app = Flask(__name__)

    app.register_blueprint(students_bp)

    return app
