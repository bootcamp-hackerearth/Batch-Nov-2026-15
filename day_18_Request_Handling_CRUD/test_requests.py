
import requests

URL = "http://127.0.0.1:5000/trainees"


# Test 1: Create trainee
response = requests.post(
    URL,
    json={
        "name": "Varshini",
        "score": 85
    }
)

print("TEST 1: Create trainee")
print("Status:", response.status_code)
print("Response:", response.json())


# Test 2: Missing body
response = requests.post(URL)

print("\nTEST 2: Missing body")
print("Status:", response.status_code)
print("Response:", response.json())


# Test 3: Invalid score
response = requests.post(
    URL,
    json={
        "name": "Varshini",
        "score": 105
    }
)

print("\nTEST 3: Invalid score")
print("Status:", response.status_code)
print("Response:", response.json())


# Test 4: Get all trainees
response = requests.get(URL)

print("\nTEST 4: Get all trainees")
print("Status:", response.status_code)
print("Response:", response.json())
