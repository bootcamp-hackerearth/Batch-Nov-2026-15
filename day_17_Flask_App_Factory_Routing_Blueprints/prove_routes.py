
from api import create_app

app = create_app()
client = app.test_client()

# 1. List trainees
response = client.get("/trainees?status=active")
print("LIST:", response.status_code, response.json)

# 2. Get one trainee
response = client.get("/trainees/101")
print("GET ONE:", response.status_code, response.json)

# 3. Create trainee
response = client.post("/trainees")
print("CREATE:", response.status_code, response.json)

# 4. Replace trainee
response = client.put("/trainees/101")
print("REPLACE:", response.status_code, response.json)

# 5. Delete trainee
response = client.delete("/trainees/101")
print("DELETE:", response.status_code)

# 6. Prove automatic 405
response = client.post("/trainees/101")
print("405 PROOF:", response.status_code)
