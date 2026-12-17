def create_payload(email="alice@example.com", score=90):
    return {"name": "Alice", "email": email, "score": score, "batch_id": 1}

def test_list_trainees(client):
    response = client.get("/api/v1/trainees")
    assert response.status_code == 200
    assert response.get_json()["data"] == []

def test_create_trainee(client):
    response = client.post("/api/v1/trainees", json=create_payload())
    assert response.status_code == 201
    assert response.get_json()["data"]["name"] == "Alice"

def test_full_trainee_lifecycle(client):
    created = client.post("/api/v1/trainees", json=create_payload("frank@example.com", 70))
    assert created.status_code == 201
    trainee_id = created.get_json()["data"]["id"]

    fetched = client.get(f"/api/v1/trainees/{trainee_id}")
    assert fetched.status_code == 200
    assert fetched.get_json()["data"]["email"] == "frank@example.com"

    updated = client.patch(f"/api/v1/trainees/{trainee_id}", json={"score": 85})
    assert updated.status_code == 200
    assert updated.get_json()["data"]["score"] == 85

    deleted = client.delete(f"/api/v1/trainees/{trainee_id}")
    assert deleted.status_code == 204

    missing = client.get(f"/api/v1/trainees/{trainee_id}")
    assert missing.status_code == 404

def test_missing_field_returns_400(client):
    response = client.post("/api/v1/trainees", json={"name": "Bob"})
    assert response.status_code == 400

def test_bad_score_returns_422(client):
    response = client.post("/api/v1/trainees", json=create_payload("eve@example.com", 150))
    assert response.status_code == 422

def test_duplicate_email_returns_409(client):
    client.post("/api/v1/trainees", json=create_payload("duplicate@example.com"))
    response = client.post("/api/v1/trainees", json=create_payload("duplicate@example.com"))
    assert response.status_code == 409

def test_passing_filter_and_pagination(client):
    client.post("/api/v1/trainees", json=create_payload("pass@example.com", 80))
    client.post("/api/v1/trainees", json=create_payload("fail@example.com", 40))
    response = client.get("/api/v1/trainees?status=passing&page=1&per_page=1")
    assert response.status_code == 200
    assert len(response.get_json()["data"]) == 1

def test_missing_trainee_returns_404(client):
    response = client.get("/api/v1/trainees/99999")
    assert response.status_code == 404
