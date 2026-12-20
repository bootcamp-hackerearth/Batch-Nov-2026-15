
import requests

URL = "http://127.0.0.1:5000/trainees"


# TEST 1: POST - Create trainee
response = requests.post(
    URL,
    json={"name": "Varshini", "score": 85}
)

print("\nTEST 1: POST Create")
print(response.status_code)
print(response.json())


# TEST 2: GET - List trainees
response = requests.get(URL)

print("\nTEST 2: GET All")
print(response.status_code)
print(response.json())


# TEST 3: GET - Get one trainee
response = requests.get(f"{URL}/1")

print("\nTEST 3: GET One")
print(response.status_code)
print(response.json())


# TEST 4: PUT - Replace trainee
# Same partial body used for PUT and PATCH
response = requests.put(
    f"{URL}/1",
    json={"score": 85}
)

print("\nTEST 4: PUT Replace")
print(response.status_code)
print(response.json())


# TEST 5: PATCH - Update trainee
response = requests.patch(
    f"{URL}/1",
    json={"score": 85}
)

print("\nTEST 5: PATCH Update")
print(response.status_code)
print(response.json())


# TEST 6: DELETE - Delete trainee
response = requests.delete(f"{URL}/1")

print("\nTEST 6: DELETE Trainee")
print(response.status_code)
print(repr(response.text))


# TEST 7: GET deleted trainee
response = requests.get(f"{URL}/1")

print("\nTEST 7: GET Deleted Trainee")
print(response.status_code)
print(response.json())
