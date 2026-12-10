
from flask import jsonify, request


def register_trainee_routes(app):

    # 1. LIST TRAINEES - GET
    # Optional query parameter: ?status=active
    @app.route("/trainees", methods=["GET"])
    def list_trainees():

        status = request.args.get("status")

        return jsonify({
            "message": "List trainees route working",
            "status": status
        }), 200

    # 2. GET ONE TRAINEE - GET
    @app.route("/trainees/<int:trainee_id>", methods=["GET"])
    def get_trainee(trainee_id):

        return jsonify({
            "message": "Get trainee route working",
            "trainee_id": trainee_id
        }), 200

    # 3. CREATE TRAINEE - POST
    @app.route("/trainees", methods=["POST"])
    def create_trainee():

        data = request.get_json(silent=True)

        return jsonify({
            "message": "Create trainee route working",
            "received_data": data
        }), 201

    # 4. REPLACE TRAINEE - PUT
    @app.route("/trainees/<int:trainee_id>", methods=["PUT"])
    def replace_trainee(trainee_id):

        data = request.get_json(silent=True)

        return jsonify({
            "message": "Replace trainee route working",
            "trainee_id": trainee_id,
            "received_data": data
        }), 200

    # 5. DELETE TRAINEE - DELETE
    @app.route("/trainees/<int:trainee_id>", methods=["DELETE"])
    def delete_trainee(trainee_id):

        print("Deleted trainee ID:", trainee_id)

        return "", 204
