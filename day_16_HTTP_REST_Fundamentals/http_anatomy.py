import requests

# 1. GET Request
url = "https://jsonplaceholder.typicode.com/posts/1"

resp = requests.get(url)

print("========== GET REQUEST ANATOMY ==========")

# Request anatomy
print("\n1. METHOD:")
print(resp.request.method)

print("\n2. PATH / URL:")
print(resp.request.url)

print("\n3. REQUEST HEADERS:")
print(dict(resp.request.headers))

# Response anatomy
print("\n4. STATUS LINE (Status Code):")
print(resp.status_code)

print("\n5. RESPONSE HEADERS:")
print(dict(resp.headers))

print("\n6. RESPONSE BODY:")
print(resp.json())


# 2. POST Request using json=

post_url = "https://jsonplaceholder.typicode.com/posts"

payload = {
    "title": "Python Learning",
    "body": "Learning HTTP requests",
    "userId": 1
}

json_resp = requests.post(post_url, json=payload)

print("\n========== POST USING JSON ==========")
print("Content-Type sent:")
print(json_resp.request.headers.get("Content-Type"))

# POST Request using data=

data_resp = requests.post(post_url, data=payload)

print("\n========== POST USING DATA ==========")
print("Content-Type sent:")
print(data_resp.request.headers.get("Content-Type"))