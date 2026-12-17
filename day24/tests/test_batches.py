def test_list_batches(client):
    response = client.get("/api/v1/batches")
    assert response.status_code == 200
    assert response.get_json()["data"][0]["name"] == "Test Batch"

def test_batch_trainees_relationship(client):
    response = client.get("/api/v1/batches/1/trainees")
    assert response.status_code == 200
    assert response.get_json()["data"] == []
