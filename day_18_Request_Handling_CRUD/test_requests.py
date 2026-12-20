
import requests

URL = "http://127.0.0.1:5000/trainees"


# Test 1: Valid request WITH body
response = requests.post(
    URL,
    json={"name": "Varshini", "score": 85}
)

print("Test 1: With body")
print("Status:", response.status_code)
print("Response:", response.json())


# Test 2: Request WITHOUT body
response = requests.post(URL)

print("\nTest 2: Without body")
print("Status:", response.status_code)
print("Response:", response.json())


# Test 3: Empty name
response = requests.post(
    URL,
    json={"name": "", "score": 85}
)

print("\nTest 3: Empty name")
print("Status:", response.status_code)
print("Response:", response.json())


# Test 4: Invalid score
response = requests.post(
    URL,
    json={"name": "Varshini", "score": 105}
)

print("\nTest 4: Invalid score")
print("Status:", response.status_code)
print("Response:", response.json())
