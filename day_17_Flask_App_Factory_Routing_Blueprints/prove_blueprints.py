
from api import create_app
from flask import url_for

app = create_app()

# Test url_for with v1 prefix
with app.test_request_context():
    url = url_for("trainees.get_trainee", trainee_id=7)
    print("url_for with v1 prefix:", url)

# Test both Blueprints
client = app.test_client()

response = client.get("/api/v1/trainees")
print("Trainees:", response.status_code, response.json)

response = client.get("/api/v1/trainees/7")
print("Get trainee:", response.status_code, response.json)

response = client.get("/api/v1/batches")
print("Batches:", response.status_code, response.json)
