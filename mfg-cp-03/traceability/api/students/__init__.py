from flask import Blueprint, jsonify

students_bp = Blueprint(
    "students",
    __name__,
    url_prefix="/api/students"
)


@students_bp.route("/", methods=["GET"])
def get_students():
    return jsonify({
        "message": "Students API is working",
        "students": []
    })