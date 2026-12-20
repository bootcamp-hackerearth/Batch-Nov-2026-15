
def test_trainee_lifecycle(client):

    # 1. CREATE
    create_response = client.post(
        "/trainees",
        json={
            "name": "Varshini",
            "score": 85
        }
    )

    assert create_response.status_code == 201

    created_data = create_response.get_json()

    assert created_data["status"] == "success"
    assert created_data["message"] == "Trainee created successfully"
    assert created_data["data"]["name"] == "Varshini"
    assert created_data["data"]["score"] == 85

    trainee_id = created_data["data"]["id"]

    # 2. GET ONE
    get_response = client.get(
        "/trainees/{}".format(trainee_id)
    )

    assert get_response.status_code == 200

    get_data = get_response.get_json()

    assert get_data["status"] == "success"
    assert get_data["message"] == "Trainee retrieved successfully"
    assert get_data["data"]["id"] == trainee_id
    assert get_data["data"]["name"] == "Varshini"

    # 3. UPDATE
    update_response = client.patch(
        "/trainees/{}".format(trainee_id),
        json={"score": 95}
    )

    assert update_response.status_code == 200

    update_data = update_response.get_json()

    assert update_data["status"] == "success"
    assert update_data["message"] == "Trainee updated successfully"
    assert update_data["data"]["score"] == 95
    assert update_data["data"]["name"] == "Varshini"

    # 4. DELETE
    delete_response = client.delete(
        "/trainees/{}".format(trainee_id)
    )

    assert delete_response.status_code == 204
    assert delete_response.data == b""

    # 5. CONFIRM DELETED TRAINEE RETURNS 404
    missing_response = client.get(
        "/trainees/{}".format(trainee_id)
    )

    assert missing_response.status_code == 404

    missing_data = missing_response.get_json()

    assert missing_data["status"] == "error"
    assert missing_data["message"] == "Trainee not found"
    assert missing_data["data"] is None


def test_get_all_trainees(client):

    response = client.get("/trainees")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"
    assert data["message"] == "Trainees retrieved successfully"
    assert isinstance(data["data"], list)


def test_create_trainee(client):

    response = client.post(
        "/trainees",
        json={"name": "Arun", "score": 75}
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["status"] == "success"
    assert data["data"]["name"] == "Arun"
    assert data["data"]["score"] == 75


def test_create_trainee_without_body(client):

    response = client.post("/trainees")

    assert response.status_code == 400

    data = response.get_json()

    assert data["status"] == "error"
    assert data["data"] is None
    assert data["message"] == "Request body is required"


def test_create_trainee_with_invalid_score(client):

    response = client.post(
        "/trainees",
        json={"name": "Priya", "score": 120}
    )

    assert response.status_code == 422

    data = response.get_json()

    assert data["status"] == "error"
    assert data["data"] is None
    assert data["message"] == "Score must be between 0 and 100"


def test_get_nonexistent_trainee(client):

    response = client.get("/trainees/99999")

    assert response.status_code == 404

    data = response.get_json()

    assert data["status"] == "error"
    assert data["data"] is None
    assert data["message"] == "Trainee not found"


def test_update_trainee(client):

    create_response = client.post(
        "/trainees",
        json={"name": "Kavin", "score": 60}
    )

    trainee_id = create_response.get_json()["data"]["id"]

    response = client.put(
        "/trainees/{}".format(trainee_id),
        json={"name": "Kavin Updated", "score": 90}
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"
    assert data["data"]["name"] == "Kavin Updated"
    assert data["data"]["score"] == 90
