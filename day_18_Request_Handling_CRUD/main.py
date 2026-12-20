
from flask import Flask
from api.routes.trainees import trainees_bp

app = Flask(__name__)

app.register_blueprint(trainees_bp)

if __name__ == "__main__":
    app.run(debug=True)
