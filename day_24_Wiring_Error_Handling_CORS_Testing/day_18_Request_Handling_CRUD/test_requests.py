
import requests

URL = "http://127.0.0.1:5000/trainees"


# TEST 1: Create trainee
response = requests.post(
    URL,
    json={"name": "Varshini", "score": 85}
)

print("\nTEST 1: CREATE")
print(response.status_code)
print(response.json())


# TEST 2: Get all trainees
response = requests.get(URL)

print("\nTEST 2: GET ALL")
print(response.status_code)
print(response.json())


# TEST 3: Get one trainee
trainee_id = response.json()["data"][0]["id"]

response = requests.get(f"{URL}/{trainee_id}")

print("\nTEST 3: GET ONE")
print(response.status_code)
print(response.json())


# TEST 4: Passing filter
response = requests.get(
    URL,
    params={"status": "passing"}
)

print("\nTEST 4: PASSING FILTER")
print(response.status_code)
print(response.json())


# TEST 5: Pagination
response = requests.get(
    URL,
    params={"page": 1, "per_page": 2}
)

print("\nTEST 5: PAGINATION")
print(response.status_code)
print(response.json())


# TEST 6: PUT
response = requests.put(
    f"{URL}/{trainee_id}",
    json={"name": "Varshini Raj", "score": 90}
)

print("\nTEST 6: PUT")
print(response.status_code)
print(response.json())


# TEST 7: PATCH
response = requests.patch(
    f"{URL}/{trainee_id}",
    json={"score": 95}
)

print("\nTEST 7: PATCH")
print(response.status_code)
print(response.json())


# TEST 8: DELETE
response = requests.delete(f"{URL}/{trainee_id}")

print("\nTEST 8: DELETE")
print(response.status_code)
print(repr(response.text))
