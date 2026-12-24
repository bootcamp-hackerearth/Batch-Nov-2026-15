import os
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()
migrate = Migrate()


def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    migrate.init_app(app, db)

    from app import models

    @app.route("/")
    def home():
        return jsonify({"message": "Student API is running"})

    @app.route("/api/students", methods=["GET"])
    def get_students():
        students = models.Student.query.all()

        return jsonify([
            {
                "id": student.id,
                "name": student.name,
                "email": student.email,
                "age": student.age
            }
            for student in students
        ])

    @app.route("/api/students/<int:student_id>", methods=["GET"])
    def get_student(student_id):
        student = db.session.get(models.Student, student_id)

        if student is None:
            return jsonify({"error": "Student not found"}), 404

        return jsonify({
            "id": student.id,
            "name": student.name,
            "email": student.email,
            "age": student.age
        })

    @app.route("/api/students", methods=["POST"])
    def create_student():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "JSON object required"}), 400

        name = data.get("name")
        email = data.get("email")
        age = data.get("age")

        if not isinstance(name, str) or not name.strip():
            return jsonify({"error": "Name is required"}), 400

        if not isinstance(email, str) or not email.strip():
            return jsonify({"error": "Email is required"}), 400

        if age is not None and (type(age) is not int or age < 0):
            return jsonify({"error": "Age must be a non-negative integer"}), 400

        student = models.Student(
            name=name.strip(),
            email=email.strip(),
            age=age
        )

        db.session.add(student)

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            return jsonify({"error": "Could not create student. Email may already exist."}), 409

        return jsonify({
            "message": "Student created successfully",
            "id": student.id
        }), 201

    @app.route("/api/students/<int:student_id>", methods=["DELETE"])
    def delete_student(student_id):
        student = db.session.get(models.Student, student_id)

        if student is None:
            return jsonify({"error": "Student not found"}), 404

        db.session.delete(student)
        db.session.commit()

        return jsonify({"message": "Student deleted successfully"})

    return app