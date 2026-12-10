from flask import Blueprint, jsonify

students = Blueprint("students", __name__)


@students.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Students API is working!"
    })