import requests

url = "https://jsonplaceholder.typicode.com/posts"

# GET request twice
get1 = requests.get(url + "/1")
get2 = requests.get(url + "/1")

print("GET REQUEST 1:", get1.status_code)
print("GET REQUEST 2:", get2.status_code)

print("GET RESPONSE 1:", get1.json())
print("GET RESPONSE 2:", get2.json())


# POST twice

payload = {
    "title": "Idempotency Test",
    "body": "Testing POST request",
    "userId": 1
}

post1 = requests.post(url, json=payload)
post2 = requests.post(url, json=payload)

print("\nPOST REQUEST 1 ID:", post1.json().get("id"))
print("POST REQUEST 2 ID:", post2.json().get("id"))



# STATUS CODE TESTING


# 200 - OK
response_200 = requests.get(url + "/1")

# 201 - Created
response_201 = requests.post(
    url,
    json={"title": "Test", "body": "Status test", "userId": 1}
)

# 404 - Not Found
response_404 = requests.get(url + "/999999")

# 400 - Bad Request (malformed JSON)
response_400 = requests.post(
    url,
    data='{"title": ',
    headers={"Content-Type": "application/json"}
)

print("\n========== STATUS CODE RESULTS ==========")

print("200 | 2xx | OK - Successful GET:", response_200.status_code)
print("201 | 2xx | Created - Successful POST:", response_201.status_code)
print("404 | 4xx | Not Found:", response_404.status_code)
print("400 | 4xx | Bad Request - Malformed JSON:", response_400.status_code)


# STATUS CODE CLASSIFICATION


def classify_status(code: int) -> str:

    if code // 100 == 2:
        return "success"

    elif code // 100 == 4:
        return "client error"

    elif code // 100 == 5:
        return "server error"

    else:
        return "unknown"
    
    # Test against all four actual status codes

status_codes = [
    response_200.status_code,
    response_201.status_code,
    response_404.status_code,
    response_400.status_code
]

print("\n========== STATUS CLASSIFICATION ==========")

for code in status_codes:
    print(code, ":", classify_status(code))