from flask import Blueprint

batches_bp = Blueprint('batches', __name__)

batches = [
    {"id": 1, "name": "Python Batch"},
    {"id": 2, "name": "Flask Batch"}
]


@batches_bp.route('/', methods=['GET'])
def get_batches():
    return {"batches": batches}