
import requests

URL = "http://127.0.0.1:5000/trainees"


# TEST 1: Get all trainees
response = requests.get(URL)

print("\nTEST 1: All Trainees")
print(response.status_code)
print(response.json())


# TEST 2: Passing trainees only
response = requests.get(
    URL,
    params={"status": "passing"}
)

print("\nTEST 2: Passing Trainees")
print(response.status_code)
print(response.json())


# TEST 3: Pagination
response = requests.get(
    URL,
    params={
        "page": 1,
        "per_page": 2
    }
)

print("\nTEST 3: Pagination")
print(response.status_code)
print(response.json())


# TEST 4: Filtering + Pagination
response = requests.get(
    URL,
    params={
        "status": "passing",
        "page": 1,
        "per_page": 1
    }
)

print("\nTEST 4: Passing + Pagination")
print(response.status_code)
print(response.json())


# TEST 5: Invalid page
response = requests.get(
    URL,
    params={"page": 0}
)

print("\nTEST 5: Invalid Page")
print(response.status_code)
print(response.json())
