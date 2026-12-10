
from flask import Blueprint

students_bp = Blueprint(
    "students",
    __name__,
    url_prefix="/api/students"
)

from api.students import routes
