
from flask import Blueprint, jsonify

from services.trace_service import (
    get_backward_trace,
    get_forward_trace,
    get_recall_scope,
)


trace_bp = Blueprint("trace", __name__, url_prefix="/api/trace")


@trace_bp.route("/backward/<lot_id>", methods=["GET"])
def backward_trace(lot_id):
    try:
        result = get_backward_trace(lot_id)
        return jsonify(result), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 404


@trace_bp.route("/forward/<lot_id>", methods=["GET"])
def forward_trace(lot_id):
    try:
        result = get_forward_trace(lot_id)
        return jsonify(result), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 404


@trace_bp.route("/recall/<lot_id>", methods=["GET"])
def recall_scope(lot_id):
    try:
        result = get_recall_scope(lot_id)
        return jsonify(result), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 404
