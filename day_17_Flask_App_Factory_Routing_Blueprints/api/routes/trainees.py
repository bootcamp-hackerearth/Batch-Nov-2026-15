
from flask import request, jsonify


def register_trainee_routes(app):

    # 1. List trainees - GET
    @app.route("/trainees", methods=["GET"])
    def list_trainees():
        status = request.args.get("status")

        return jsonify({
            "message": "List trainees route",
            "status": status
        }), 200

    # 2. Get one trainee - GET
    @app.route("/trainees/<int:trainee_id>", methods=["GET"])
    def get_trainee(trainee_id):
        return jsonify({
            "message": "Get trainee route",
            "trainee_id": trainee_id
        }), 200

    # 3. Create trainee - POST
    @app.route("/trainees", methods=["POST"])
    def create_trainee():
        return jsonify({
            "message": "Create trainee route"
        }), 201

    # 4. Replace trainee - PUT
    @app.route("/trainees/<int:trainee_id>", methods=["PUT"])
    def replace_trainee(trainee_id):
        return jsonify({
            "message": "Replace trainee route",
            "trainee_id": trainee_id
        }), 200

    # 5. Delete trainee - DELETE
    @app.route("/trainees/<int:trainee_id>", methods=["DELETE"])
    def delete_trainee(trainee_id):
        return "", 204
